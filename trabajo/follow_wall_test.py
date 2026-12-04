from robobopy.Robobo import Robobo
from behaviour_mod.behaviour import Behaviour
from robobopy.utils.IR import IR
from robobopy.utils.Sounds import Sounds
from behaviour_mod.behaviour import Behaviour
from robobopy.utils.BlobColor import BlobColor
import numpy as np
rob = Robobo("localhost")
rob.connect()
speed = 15
turn_speed = 5
side_distance = 80
goal = 50
kp = 0.05
ki = 0.01
kd = 0.1
integral = 0
previous_error = 0
def normalize_angle(angle):
    return (angle + 180) % 360 - 180
def turn_degrees(degrees):
    print("Tap detected, turning ",degrees," degrees")
    #minus for compliant convention from task description
    current_direction = -rob.readOrientationSensor().yaw
    goal=normalize_angle(current_direction + degrees)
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

def go_to_wall(rob, distance ):
    global speed
    global turn_speed
    global side_distance
    global kd
    global ki
    global kp
    global previous_error
    global integral
    error = rob.readIRSensor(IR.FrontLL) - distance
    integral = integral + error
    derivative = error - previous_error
    correction = round(error * kp + integral * ki +
    derivative * kd)
    previous_error = error
    correction = correction
    right_speed = speed - correction
    left_speed = speed + correction
    print(left_speed, right_speed)

    rob.moveWheels(right_speed, left_speed)
    rob.wait(0.1)
    if(rob.readIRSensor(IR.FrontC)>80):
        turn_degrees(90)
    
while(True):
    go_to_wall(rob, side_distance)

