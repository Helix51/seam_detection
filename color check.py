import cv2
import numpy as np

# Load image
image = cv2.imread("testing.PNG")

# Check if the image is loaded correctly
if image is None:
    print("Error: Image not loaded. Check the file path.")
    exit()

hsv_image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
roi = None
start_x, start_y, end_x, end_y = 0, 0, 0, 0
selecting = False

# Global HSV range storage (initialized as None)
global_min_hsv = None
global_max_hsv = None

# Mouse callback function
def select_roi(event, x, y, flags, param):
    global start_x, start_y, end_x, end_y, selecting, roi
    global global_min_hsv, global_max_hsv

    if event == cv2.EVENT_LBUTTONDOWN:  # Start selecting
        start_x, start_y = x, y
        selecting = True

    elif event == cv2.EVENT_MOUSEMOVE and selecting:  # Draw selection
        temp_image = image.copy()
        cv2.rectangle(temp_image, (start_x, start_y), (x, y), (0, 255, 0), 2)
        cv2.imshow("Select ROI", temp_image)

    elif event == cv2.EVENT_LBUTTONUP:  # Finish selecting
        end_x, end_y = x, y
        selecting = False

        # Ensure coordinates are valid
        if start_x > end_x: start_x, end_x = end_x, start_x
        if start_y > end_y: start_y, end_y = end_y, start_y

        roi = hsv_image[start_y:end_y, start_x:end_x]
        if roi.size == 0:
            print("Invalid selection. Try again.")
            return

        # Calculate min & max HSV of this selection
        min_hsv = np.min(roi, axis=(0, 1))
        max_hsv = np.max(roi, axis=(0, 1))

        # Update global HSV range
        if global_min_hsv is None:
            global_min_hsv, global_max_hsv = min_hsv, max_hsv
        else:
            global_min_hsv = np.minimum(global_min_hsv, min_hsv)
            global_max_hsv = np.maximum(global_max_hsv, max_hsv)

        # Display updated HSV range
        print(f"Selected ROI: ({start_x}, {start_y}) to ({end_x}, {end_y})")
        print(f"Current HSV Range: Min {global_min_hsv}, Max {global_max_hsv}")
        print(f"HSV range = [{int(global_min_hsv[0])}-{int(global_max_hsv[0])}, "
              f"{int(global_min_hsv[1])}-{int(global_max_hsv[1])}, "
              f"{int(global_min_hsv[2])}-{int(global_max_hsv[2])}]")

# Display image and wait for user to select ROI
cv2.imshow("Select ROI", image)
cv2.setMouseCallback("Select ROI", select_roi)
cv2.waitKey(0)
cv2.destroyAllWindows()
