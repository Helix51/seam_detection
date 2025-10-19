import rospy
import re
import moveit_commander
import geometry_msgs.msg
from std_msgs.msg import String
from tf.transformations import quaternion_from_euler
from aubo_msgs.srv import SetIO

# Initialize MoveIt!
moveit_commander.roscpp_initialize([])
rospy.init_node('yolo_listener', anonymous=True)

# Robot arm setup
group_name = "manipulator"
group = moveit_commander.MoveGroupCommander(group_name)

# Suction cup control
gripper = rospy.ServiceProxy('/aubo_driver/set_io', SetIO)

# Drop-off location (manually set)
drop_off_xyz = [0.321, -0.442, 0.831]
drop_off_xyzw = [0.707, 0, 0, 0.707]  # Fixed downward orientation

def callback(data):
    rospy.loginfo("Received detection data: %s", data.data)

    # Extract centroid and depth from message
    lines = data.data.split("\n")
    for line in lines:
        if "Centroid=" in line and "Depth=" in line:
            parts = re.findall(r"[-+]?\d*\.\d+|\d+", line)  # Extract numbers
            centroid_x, centroid_y = float(parts[0]), float(parts[1])
            depth_x, depth_y, depth_z = float(parts[2]), float(parts[3]), float(parts[4])

            rospy.loginfo(f"Extracted 3D Centroid: ({depth_x}, {depth_y}, {depth_z})")

            # Move the robotic arm to the detected defect location
            pose_goal = geometry_msgs.msg.Pose()
            pose_goal.position.x = depth_x
            pose_goal.position.y = depth_y
            pose_goal.position.z = depth_z

            # Fixed downward-facing orientation for suction
            pose_goal.orientation.x = 0.707
            pose_goal.orientation.y = 0
            pose_goal.orientation.z = 0
            pose_goal.orientation.w = 0.707

            group.set_pose_target(pose_goal)
            plan = group.go(wait=True)

            # Activate suction cup
            gripper(1, 8, 1)
            rospy.sleep(1)  # Wait for suction to activate

            # Move to drop-off location
            pose_goal.position.x = drop_off_xyz[0]
            pose_goal.position.y = drop_off_xyz[1]
            pose_goal.position.z = drop_off_xyz[2]

            pose_goal.orientation.x = drop_off_xyzw[0]
            pose_goal.orientation.y = drop_off_xyzw[1]
            pose_goal.orientation.z = drop_off_xyzw[2]
            pose_goal.orientation.w = drop_off_xyzw[3]

            group.set_pose_target(pose_goal)
            plan = group.go(wait=True)

            # Deactivate suction cup (release PCB)
            gripper(1, 8, 0)
            rospy.sleep(1)

def listener():
    rospy.Subscriber("chatter", String, callback)
    rospy.spin()

if __name__ == '__main__':
    try:
        listener()
    except rospy.ROSInterruptException:
        pass
    finally:
        moveit_commander.roscpp_shutdown()

