import cv2
#camera read
cam=cv2.VideoCapture(0) #0-computers cam or 1-external cam
while True:
    ret, frame = cam.read()

    #to display
    cv2.imshow('My cam',frame)  #name,parameter

    if cv2.waitKey(1) == ord('q'):
        break
cam.release()
cv2.destroyAllWindows()
