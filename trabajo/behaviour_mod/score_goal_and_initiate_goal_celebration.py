#
# Comportamiento de máxima prioridad para la aproximación final al pilar
#

import os
import time

from behaviour_mod.behaviour import Behaviour
from robobopy.utils.BlobColor import BlobColor
import numpy as np

TARGET_COLOR = BlobColor.GREEN
KP = 0.2
KI = 0.02
KD = 0.1
SPEED = 7
PURSUIT_SIZE_THRESHOLD = 120

def normalize_angle(angle):
    return (angle + 180) % 360 - 180
def turn_degrees(rob,degrees):
    print("Tap detected, turning ",degrees," degrees")
    #minus for compliant convention from task description
    current_direction = -rob.readOrientationSensor().yaw
    goal=90
    error=normalize_angle(goal-current_direction)
    # correction loop with treshold of 2 degrees
    while(abs(error)>2):
        current_direction = -rob.readOrientationSensor().yaw
        error=normalize_angle(goal-current_direction)
        speed=round(0.3*error)
        # clip speed to avoid too slow or too fast movement
        # at 1 it stops moving
        speed = np.clip(speed,2,10) if speed > 0 else np.clip(speed,-10,-2)
        print("Current: ",current_direction," | Goal: ",goal," | Error: ",error," | Speed: ",speed)

        rob.moveWheels(-speed,speed)
        rob.wait(0.2)
    rob.stopMotors()
    print("Turn completed. Current direction: ",-rob.readOrientationSensor().yaw)



class Score_goal_and_initiate_goal_celebration(Behaviour):
    def __init__(self, robot, supress_list, params):
        super().__init__(robot, supress_list, params)
        self.integral = 0
        self.previous_error = 0
        self.goal = None
        self.goal_pursuit=False
        self.params=params
    

    def take_control(self):
        if not self.supress:
            
                
            blob = self.robot.readColorBlob(TARGET_COLOR)
            if blob.size > PURSUIT_SIZE_THRESHOLD:
                self.goal_pursuit=True
                return self.goal_pursuit
        

    def action(self):
        print("----> control: Goal Pursuit (TOP PRIORITY)")
        # Suppress all lower-priority behaviours (FindGoal, AvoidObstacles, etc.)
        for bh in self.supress_list:
            bh.supress = True

        self.integral = 0
        self.previous_error = 0
        self.goal = None

        try:
            while not self.stopped() and not self.supress:
                self.robot.wait(0.1)
                blob = self.robot.readColorBlob(TARGET_COLOR)

                if blob.size == 0:
                    print("Goal lost during pursuit")
                    break

                angle = self.robot.readOrientationSensor().yaw

                # Lock the offset target (20 or 80) once upon entering pursuit
                if self.goal is None:
                    self.goal = 10 if angle >= 0 else 90

                error = blob.posx - self.goal
                print(f"Pursuit -> Size: {blob.size} | Goal: {self.goal} | Error: {error} | Yaw: {angle}")

                # Aligned with the offset edge -> execute final drive and terminate
                if abs(error) < 5:
                    for bh in self.supress_list:
                        bh.supress = True

                    print("Start final drive:", time.time())
                    self.robot.moveWheelsByTime(7, 7, 7, wait=True)
                    print("End final drive:", time.time())

                    self.robot.stopMotors()
                    self.robot.moveWheelsByTime(0,0,2, wait=True)
                    self.robot.moveWheelsByTime(-7,-7,4,wait=True)
                    turn_degrees(self.robot,90)
                    self.robot.moveWheelsByTime(7, 7, 7, wait=True)
                    self.params["GOAL"]=True

                    

                # PID alignment toward self.goal (20 or 80)
                self.integral += error
                self.integral = max(-100, min(100, self.integral))
                derivative = error - self.previous_error
                correction = round(
                    KP * error + KI * self.integral + KD * derivative
                )
                correction = max(-SPEED, min(SPEED, correction))

                right_speed = max(-SPEED, min(SPEED, SPEED + correction))
                left_speed = max(-SPEED, min(SPEED, SPEED - correction))

                self.previous_error = error
                self.robot.moveWheels(left_speed, right_speed)

        finally:
            self.robot.stopMotors()
            for bh in self.supress_list:
                bh.supress = False