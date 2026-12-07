#
# Script de prueba para calibrar AvoidRival en un mundo con un único blob rojo.
# El robot avanza recto hasta que el rival entra en la zona de peligro,
# lo esquiva en arco y se para al terminar.
#
# Ejecutar desde la carpeta "trabajo":  python test_avoid_rival.py
# Ajusta las constantes de abajo y, cuando funcione, cópialas a avoid_rival.py
#

import time

from robobopy.Robobo import Robobo
from robobopy.utils.BlobColor import BlobColor

ROBOBO_IP = "localhost"
RIVAL_COLOR = BlobColor.RED

# --- Cuándo se considera que un rival es una amenaza ---
RIVAL_MIN_SIZE = 40
RIVAL_NEAR_POSY = 55
DANGER_X_MIN = 20
DANGER_X_MAX = 80

# --- Cuándo se considera que ya lo hemos esquivado ---
CLEAR_X_MIN = 8
CLEAR_X_MAX = 92

# --- Movimiento ---
FAST = 7
SLOW = 2
CLEAR_FORWARD_TIME = 0.6
MAX_DODGE_TIME = 10
MAX_TOTAL_TIME = 60          # seguridad: el test se corta solo pasado este tiempo

LOOP_DT = 0.1


def log(phase, blob, extra=""):
    print(f"[{phase:6}] size={blob.size:4} posx={blob.posx:4} posy={blob.posy:4} {extra}")


def rival_in_danger(blob):
    return (
        blob.size > RIVAL_MIN_SIZE
        and blob.posy > RIVAL_NEAR_POSY
        and DANGER_X_MIN < blob.posx < DANGER_X_MAX
    )


def dodge(rob):
    blob = rob.readColorBlob(RIVAL_COLOR)
    turn_right = blob.posx < 50
    print(f">>> ESQUIVANDO hacia {'la derecha' if turn_right else 'la izquierda'} "
          f"(rival en posx={blob.posx}, posy={blob.posy}, size={blob.size})")

    start = time.time()
    while time.time() - start < MAX_DODGE_TIME:
        if turn_right:
            rob.moveWheels(FAST, SLOW)
        else:
            rob.moveWheels(SLOW, FAST)
        rob.wait(LOOP_DT)

        blob = rob.readColorBlob(RIVAL_COLOR)
        gone = blob.size <= RIVAL_MIN_SIZE
        out_of_path = blob.posx < CLEAR_X_MIN or blob.posx > CLEAR_X_MAX
        log("DODGE", blob, f"gone={gone} out_of_path={out_of_path}")

        if gone or out_of_path:
            print(">>> Rival esquivado, avance recto para rebasarlo")
            rob.moveWheels(FAST, FAST)
            rob.wait(CLEAR_FORWARD_TIME)
            return True

    print(">>> TIMEOUT esquivando (revisa CLEAR_X_MIN/MAX o MAX_DODGE_TIME)")
    return False


def main():
    rob = Robobo(ROBOBO_IP)
    rob.connect()
    rob.wait(1)
    # Si readColorBlob(RED) siempre devuelve size 0, descomenta la línea:
    # rob.setActiveBlobs(True, True, True, False)   # rojo, verde, azul, custom

    try:
        rob.moveTiltTo(105, 10, wait=True)
        start = time.time()

        while time.time() - start < MAX_TOTAL_TIME:
            blob = rob.readColorBlob(RIVAL_COLOR)
            log("DRIVE", blob, f"danger={rival_in_danger(blob)}")

            if rival_in_danger(blob):
                dodge(rob)
                break

            rob.moveWheels(FAST, FAST)
            rob.wait(LOOP_DT)
        else:
            print(">>> Tiempo máximo del test sin encontrar al rival")

    except KeyboardInterrupt:
        pass
    finally:
        rob.stopMotors()
        rob.disconnect()
        print("Test terminado")


if __name__ == "__main__":
    main()