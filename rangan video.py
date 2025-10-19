import cv2
import numpy as np
from skimage.morphology import skeletonize
from itertools import combinations

# Open video file or webcam (0 for webcam)
video_path = "1.mp4"  # Change to 0 for webcam
cap = cv2.VideoCapture(video_path)

# Get video properties for saving output
frame_width = int(cap.get(3))
frame_height = int(cap.get(4))
fps = int(cap.get(cv2.CAP_PROP_FPS))

# Define video writers to save outputs
out = cv2.VideoWriter("tracked_output.mp4", cv2.VideoWriter_fourcc(*"mp4v"), fps, (frame_width, frame_height))
out_mask = cv2.VideoWriter("masked_output.mp4", cv2.VideoWriter_fourcc(*"mp4v"), fps, (frame_width, frame_height))

# Store tracked intersection points
tracked_points = []
max_distance = 20  # Threshold distance to match points across frames

def angle_between_lines(line1, line2):
    """Calculates the absolute angle between two lines in degrees."""
    x1, y1, x2, y2 = line1[0]
    x3, y3, x4, y4 = line2[0]

    v1 = np.array([x2 - x1, y2 - y1])
    v2 = np.array([x4 - x3, y4 - y3])
    dot_product = np.dot(v1, v2)
    mag_v1 = np.linalg.norm(v1)
    mag_v2 = np.linalg.norm(v2)

    if mag_v1 == 0 or mag_v2 == 0:
        return 0

    cos_theta = np.clip(dot_product / (mag_v1 * mag_v2), -1, 1)
    angle = np.degrees(np.arccos(cos_theta))
    return min(angle, 180 - angle)

def line_intersection(line1, line2, angle_threshold=11, pixel_threshold=15):
    """Finds intersection of two lines, ignoring small angles."""
    if angle_between_lines(line1, line2) < angle_threshold:
        return None

    x1, y1, x2, y2 = line1[0]
    x3, y3, x4, y4 = line2[0]
    denominator = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(denominator) < 1e-6:
        return None

    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / denominator
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / denominator

    if (
        (min(x1, x2) - pixel_threshold <= px <= max(x1, x2) + pixel_threshold)
        and (min(y1, y2) - pixel_threshold <= py <= max(y1, y2) + pixel_threshold)
        and (min(x3, x4) - pixel_threshold <= px <= max(x3, x4) + pixel_threshold)
        and (min(y3, y4) - pixel_threshold <= py <= max(y3, y4) + pixel_threshold)
    ):
        return int(px), int(py)

    return None

def update_tracked_points(new_points):
    """Tracks intersection points across frames."""
    global tracked_points

    updated_points = []
    for new_point in new_points:
        x_new, y_new = new_point
        matched = False

        for i, (x_old, y_old, age) in enumerate(tracked_points):
            if np.linalg.norm([x_new - x_old, y_new - y_old]) < max_distance:
                updated_points.append((x_new, y_new, age + 1))
                matched = True
                break
        
        if not matched:
            updated_points.append((x_new, y_new, 1))
        
    tracked_points = [p for p in updated_points if p[2] < 30]

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    lower_red = np.array([160, 60, 195])
    upper_red = np.array([180, 210, 255])
    mask = cv2.inRange(hsv, lower_red, upper_red)
    masked_result = cv2.bitwise_and(frame, frame, mask=mask)

    binary_mask = mask > 0
    skeleton = skeletonize(binary_mask)
    skeleton = np.uint8(skeleton * 255)
    edges = cv2.Canny(skeleton, 50, 150)
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=20, minLineLength=50, maxLineGap=25)
    output = frame.copy()

    if lines is not None:
        for line in lines:
            x1, y1, x2, y2 = line[0]
            cv2.line(output, (x1, y1), (x2, y2), (0, 255, 0), 2)

        new_intersections = [line_intersection(line1, line2) for line1, line2 in combinations(lines, 2)]
        new_intersections = [pt for pt in new_intersections if pt is not None]
        update_tracked_points(new_intersections)

        for x, y, age in tracked_points:
            cv2.circle(output, (x, y), 5, (0, 0, 255), -1)
            cv2.putText(output, f"{age}", (x+5, y-5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

    cv2.imshow("Tracked Intersections", output)
    cv2.imshow("Masked Result", masked_result)
    out.write(output)
    out_mask.write(masked_result)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
out.release()
out_mask.release()
cv2.destroyAllWindows()
