import rospy
from std_msgs.msg import String
from ultralytics import YOLO
import cv2
import numpy as np
import pyrealsense2 as rs
import time
import argparse

# ROS Publisher Initialization
pub = rospy.Publisher('chatter', String, queue_size=10)
rospy.init_node('yolo_talker', anonymous=True)
rate = rospy.Rate(10)  # 10 Hz


# Load YOLO model
model = YOLO("./best.pt", verbose=False)

# RealSense Camera Configuration
pipeline = rs.pipeline()
config = rs.config()
config.enable_stream(rs.stream.depth, 640, 480, rs.format.z16, 30)
config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)
profile = pipeline.start(config)

WINCODE = "RealSense Stream"

while not rospy.is_shutdown():
    # Wait for a coherent pair of frames: depth and color
    frames = pipeline.wait_for_frames()
    depth_frame = frames.get_depth_frame()
    color_frame = frames.get_color_frame()
    
    if not depth_frame or not color_frame:
        continue

    # Convert images to numpy arrays
    depth_image = np.asanyarray(depth_frame.get_data())
    color_image = np.asanyarray(color_frame.get_data())

    # Perform YOLO inference
    results = model(color_image, conf=0.7, iou=0.4, verbose=False, stream=True)
    detection_data = ""

    for result in results:
        boxes = result.boxes
        for box in boxes:
            coords = (((box.xyxy[0]).cpu()).numpy()).astype(int)
            cls_id = int(box.cls)
            conf = float(box.conf)

            # Calculate centroid
            centroid_x = (coords[0] + coords[2]) // 2
            centroid_y = (coords[1] + coords[3]) // 2
            
            # Get depth information at centroid
            depth_intrin = depth_frame.profile.as_video_stream_profile().intrinsics
            depth_value = depth_frame.get_distance(centroid_x, centroid_y) + 0.0406527  # Add sensor offset
            depth_point = rs.rs2_deproject_pixel_to_point(depth_intrin, [centroid_x, centroid_y], depth_value)

            # Draw bounding boxes and centroid
            cv2.rectangle(color_image, tuple(coords[:2]), tuple(coords[2:]), (53, 72, 204), 2)
            cv2.putText(color_image, f"{model.names[cls_id]} [{(conf * 100):.0f}%]", 
                        (coords[0], coords[1] - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (53, 72, 204), 2)
            cv2.circle(color_image, (centroid_x, centroid_y), 5, (0, 255, 0), -1)
            cv2.putText(color_image, f"({centroid_x}, {centroid_y})", 
                        (centroid_x + 5, centroid_y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

            # Display 3D coordinates
            str3D = f"({depth_point[0]:.3f}, {depth_point[1]:.3f}, {depth_point[2]:.3f})"
            cv2.putText(color_image, str3D, (coords[0], coords[1] - 25), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)

            # Prepare detection data for ROS publishing
            detection_data += f"{model.names[cls_id]}: Centroid=({centroid_x}, {centroid_y}) Depth={str3D} Confidence={(conf * 100):.1f}%\n"

    if detection_data:
        rospy.loginfo(detection_data)
        pub.publish(detection_data)

    # Show video stream with detections
    cv2.imshow(WINCODE, color_image)
    if cv2.waitKey(1) == 27:  # Press 'Esc' to exit
        break

# Cleanup
pipeline.stop()
cv2.destroyAllWindows()

cv2.destroyAllWindows()

