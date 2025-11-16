import cv2
import mediapipe as mp
import pyautogui

pyautogui.FAILSAFE = False
screen_w , screen_h =pyautogui.size()

mp_hands= mp.solutions.hands
hands=mp_hands.Hands(max_num_hands = 2,min_detection_confidence=0.5)
mp_draw = mp.solutions.drawing_utils

cam=cv2.VideoCapture(0)
jump_line = screen_h * 0.4 #above this jump
cooldown = 0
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
            if index_y<jump_line and cooldown == 0:
                pyautogui.press("space")
                cooldown = 5
        if cooldown>0:
            cooldown -= 1


        cv2.line(frame,(0,int(jump_line)),(800,int(jump_line)),(0,255,0),2)
        cv2.imshow("dino",frame)
        
        if cv2.waitKey(1) == ord('q'):
           break
cam.release()
cam.destroyAllWindows()
            
