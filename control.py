import cv2
import mediapipe as mp
import pyautogui #graphical user interface helps to control our system 
pyautogui.FAILSAFE = False
screen_w , screen_h =pyautogui.size()

mp_hands= mp.solutions.hands
hands=mp_hands.Hands(max_num_hands = 2,min_detection_confidence=0.5)
mp_draw = mp.solutions.drawing_utils

cam=cv2.VideoCapture(0)
def is_pinch(lm):
    thumb_tip= lm[4]
    index_tip= lm[8]
    dis = abs(thumb_tip.x - index_tip.x)+ abs(thumb_tip.y - index_tip.y)
    return dis < 0.5
while True:
    ret,frame = cam.read()
    frame=cv2.flip(frame,1)
    rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
    result=hands.process(rgb)
    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame,hand_landmarks,mp_hands.HAND_CONNECTIONS)

            lm=hand_landmarks.landmark


            #cursor positions
            index_x=int(lm[8].x* screen_w)
            index_y=int(lm[8].y*screen_h)

            pyautogui.moveTo(index_x,index_y)

            #click if pinch
            if is_pinch(lm):
                pyautogui.click()
    cv2.imshow('window name',frame)
    if cv2.waitKey(1) == ord('q'):
        break
cam.release()
cam.destroyAllWindows()





























            
