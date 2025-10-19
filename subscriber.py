#!/usr/bin/env
import rospy
import re
from std_msgs.msg import String


import sys
import copy
import rospy
import moveit_commander
import moveit_msgs.msg
import geometry_msgs.msg
from std_msgs.msg import String
from sensor_msgs.msg import JointState
from moveit_commander.conversions import pose_to_list

from moveit_msgs.msg import RobotState, Constraints, OrientationConstraint,JointConstraint
def move(x,y,z):
    rospy.init_node('imma', anonymous=True)
    robot = moveit_commander.RobotCommander()

    group = moveit_commander.MoveGroupCommander("manipulator")
    # We can get the joint values from the group and adjust some of the values:
    pose_goal=geometry_msgs.msg.Pose()
    group.set_max_velocity_scaling_factor(0.1)
    waypoints = []
    pt = PointStamped()
    pt.header.frame_id = "camera_link"
    pt.header.stamp = rospy.Time(0)
    pt.point.x = x
    pt.point.y = y
    pt.point.z = z
    p = listener.transformPoint("world", pt)
    pose_goal=geometry_msgs.msg.Pose()
    pose_goal.position.x= p.point.x
    pose_goal.position.y= p.point.y
    pose_goal.position.z= p.point.z
    pose_goal.orientation.x= xyzw[0]
    pose_goal.orientation.y= xyzw[1]
    pose_goal.orientation.z= xyzw[2]
    pose_goal.orientation.w= xyzw[3]
    waypoints.append(copy.deepcopy(pose_goal))
    (plan, fraction) = group.compute_cartesian_path(waypoints,0.05,0.0) 
    print(fraction)
    if fraction>0.98:
        	print("\nPlanning Success. excecuting the plan")
        	group.execute(plan, wait=True)
        	time.sleep(1000)
                
    else :
	    	print("\nOhhh Nooo !!! Planning Failed")  

   
    xyz1 = [x,y,z]
    xyzw1 = [0.4899680905493274, 0.5005924123063643, -0.5352274351102659, -0.4720911984882038]
    pose_goal.position.x=x
    pose_goal.position.y= y
    pose_goal.position.z= z

    pose_goal.orientation.x= xyzw1[0]
    pose_goal.orientation.y= xyzw1[1]
    pose_goal.orientation.z= xyzw1[2]
    pose_goal.orientation.w= xyzw1[3]
    waypoints.append(copy.deepcopy(pose_goal))
    (plan, fraction) = group.compute_cartesian_path( waypoints, 0.05,0.0) 
    arduino  run  







def callback(data):
    rospy.loginfo("Received detection data: %s", data.data)

    # Extract centroid and depth from message
    lines = data.data.split("\n")
    for line in lines:
        if "Centroid=" in line and "Depth=" in line:
            parts = re.findall(r"[-+]?\d*\.\d+|\d+", line)  # Extract numbers
            centroid_x, centroid_y = float(parts[0]), float(parts[1])
            depth_x, depth_y, depth_z = float(parts[2]), float(parts[3]), float(parts[4])  

            rospy.loginfo("Extracted 3D Centroid: ({}, {}, {})".format(depth_x, depth_y, depth_z))
            move(depth_x,depth_y,depth_z)

def listener():
    rospy.init_node("Subscriber_Node", anonymous = True)
    rospy.Subscriber('chatter',String, callback)
    rospy.spin()
    #print(string)
if __name__ == '__main__':
    try:
        listener()
    except rospy.ROSInterruptException:
        pass
