#
#  Ejemplo de uso de threads para el desarrollo de arquitecturas reactivas (subsumida)
#

from robobopy.Robobo import Robobo

from behaviour_mod.avoid_wall import AvoidWall
from behaviour_mod.find_and_go_to_ball import FindAndGoToBall
from behaviour_mod.drive import Drive
from behaviour_mod.find_and_go_to_goal import FindAndGoToGoal
from behaviour_mod.score_goal_and_goal_celebration import GoalPursuit
from behaviour_mod.avoid_rival import AvoidRival
from behaviour_mod.follow_wall_and_play_music import FollowWallAndPlayMusic
from robobopy.utils.BlobColor import BlobColor

import time

def main():
    rob = Robobo("localhost")
    rob.connect()
    rob.wait(1)
    rob.moveTiltTo(105, 10, wait=True)
    rob.wait(1)

    try:
        # Diccionario que se pasará a los comportamientos
        # para que lo activen cuando se finalice la misión
        params = {"stop":False,"GOAL": False}

        # Creación de los comportamientos
        #drive_behaviour = Drive(rob, [], params)
        find_goal_behaviour = FindAndGoToGoal(rob, [], params)
        find_ball_behaviour = FindAndGoToBall(rob, [ find_goal_behaviour], params)
        follow_wall_behaviour = FollowWallAndPlayMusic(rob, [find_goal_behaviour, find_ball_behaviour],params)
        avoid_rival_behaviour = AvoidRival(rob, [find_ball_behaviour, find_goal_behaviour ], params)
        avoid_wall_behaviour = AvoidWall(rob, [find_ball_behaviour, find_goal_behaviour,avoid_rival_behaviour ], params)
        goal_pursuit_behaviour= GoalPursuit(rob,[find_ball_behaviour, find_goal_behaviour,  avoid_wall_behaviour],params)
        threads = [find_ball_behaviour, find_goal_behaviour, avoid_wall_behaviour,  avoid_rival_behaviour]

        find_ball_behaviour.start()
        find_goal_behaviour.start()
        avoid_wall_behaviour.start()
        follow_wall_behaviour.start()
        #drive_behaviour.start()
        goal_pursuit_behaviour.start()
        avoid_rival_behaviour.start()

        while not params["stop"]:
            time.sleep(0.1)

        for thread in threads:
            thread.join()
    except KeyboardInterrupt:
        params["stop"] = True
    finally:
        rob.stopMotors()
        rob.disconnect()

if __name__ == "__main__":
    main()
