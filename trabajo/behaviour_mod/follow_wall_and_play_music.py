from behaviour_mod.behaviour import Behaviour
from robobopy.utils.IR import IR
from robobopy.utils.Sounds import Sounds
from behaviour_mod.behaviour import Behaviour
from robobopy.utils.BlobColor import BlobColor
import numpy as np
TARGET_COLOR = BlobColor.BLUE

speed = 10
turn_speed = 5
side_distance = 75
goal = 50
kp = 0.01
ki = 0.001
kd = 0.05
integral = 0
previous_error = 0
# Octave 3
c3 = 48
cs3 = db3 = 49
d3 = 50
ds3 = eb3 = 51
e3 = 52
f3 = 53
fs3 = gb3 = 54
g3 = 55
gs3 = ab3 = 56
a3 = 57
as3 = bb3 = 58
b3 = 59

# Octave 4 (Middle C = 60)
c4 = 60
cs4 = db4 = 61
d4 = 62
ds4 = eb4 = 63
e4 = 64
f4 = 65
fs4 = gb4 = 66
g4 = 67
gs4 = ab4 = 68
a4 = 69
as4 = bb4 = 70
b4 = 71

# Octave 5
c5 = 72
cs5 = db5 = 73
d5 = 74
ds5 = eb5 = 75
e5 = 76
f5 = 77
fs5 = gb5 = 78
g5 = 79
gs5 = ab5 = 80
a5 = 81
as5 = bb5 = 82
b5 = 83

# Octave 6
c6 = 84
cs6 = db6 = 85
d6 = 86
ds6 = eb6 = 87
e6 = 88
f6 = 89
fs6 = gb6 = 90
g6 = 91
gs6 = ab6 = 92
a6 = 93
as6 = bb6 = 94
b6 = 95

# Octave 7
c7 = 96

def anthem(rob):
    half = 1.6667
    quarter = 0.8333
    eight = 0.417
    sixteenth = 0.208

    rob.playNote(f3, quarter, True)
    rob.playNote(c3, quarter, True)

    
    rob.playNote(a3, quarter, True)
    rob.playNote(f3, eight + sixteenth, True)
    rob.playNote(c4, sixteenth, True)

    rob.playNote(bb3, eight + sixteenth, True)
    rob.playNote(a3, sixteenth, True)
    rob.playNote(g3, eight + sixteenth, True)
    rob.playNote(f3, sixteenth, True)

    rob.playNote(f3, eight, True)
    rob.playNote(e3, eight, True)
    rob.playNote(d3, eight, True)
    rob.playNote(c3, eight, True)

    rob.playNote(f3, quarter, True)
    rob.playNote(g3, quarter, True)

    rob.playNote(a3, quarter + eight, True)
    rob.playNote(c4, eight, True)

    rob.playNote(bb3, eight + sixteenth, True)
    rob.playNote(a3, sixteenth, True)
    rob.playNote(g3, eight + sixteenth, True)
    rob.playNote(f3, sixteenth, True)

    rob.playNote(c4, half, False)

def normalize_angle(angle):
    return (angle + 180) % 360 - 180
def turn_degrees(rob,degrees):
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
    right_speed = np.clip(right_speed, 0, speed) if right_speed > 0 else np.clip(right_speed, -speed, 0)
    left_speed = np.clip(left_speed, 0, speed) if left_speed > 0 else np.clip(left_speed, -speed, 0)  
    print(left_speed, right_speed,rob.readIRSensor(IR.FrontC))

    rob.moveWheels(right_speed, left_speed)
    rob.wait(0.1)
    if(rob.readIRSensor(IR.FrontC)>30):
        print("Wall detected, stopping and playing anthem")
        rob.stopMotors()
        anthem(rob)
        

        return True
    return False
        
class FollowWallAndPlayMusic(Behaviour):
    def __init__(self, robot, supress_list, params):
        super().__init__(robot, supress_list, params)
        self.params=params
        self.speed = 10
        self.turn_speed = 5
        self.side_distance = 80
        self.goal = 50
        self.kp = 0.05
        self.ki = 0.01
        self.kd = 0.1
        self.integral = 0
        self.previous_error = 0
        self.music_starte=False
        

   
    def take_control(self):
        if (not self.supress )and self.params["GOAL"]:
           return True

    def action(self):
        print("----> control: FollowWall")
        if not self.music_starte:
            self.music_starte=True
            
            
        self.supress = False
        for bh in self.supress_list:
            bh.supress = True
        if go_to_wall(self.robot, side_distance):
            self.params["stop"]=True
        

       

        for bh in self.supress_list:
            bh.supress = False

         
