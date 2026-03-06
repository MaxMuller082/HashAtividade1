import hashlib
import time
from multiprocessing import Pool, Value, Lock

DIGITS = 9
MAX = 10 ** DIGITS
STEP_PRINT = 5_000_000

counter = None
lock = None

def init_globals(c, l):
    global counter, lock
    counter = c
    lock = l

def worker(args):
    inicio, fim, target = args
    num = bytearray(f"{inicio:09d}".encode())
    md5 = hashlib.md5
    count = fim - inicio

    for i in range(count):
        if md5(num).digest() == target:
            return num.decode()

        if i % STEP_PRINT == 0:
            with lock:
                counter.value += STEP_PRINT
                print("Testados:", counter.value)

        j = 8
        while j >= 0:
            if num[j] == 57:
                num[j] = 48
                j -= 1
            else:
                num[j] += 1
                break

    return None

def quebrar_md5(hash_hex, workers):
    target = bytes.fromhex(hash_hex)
    tamanho = MAX // workers

    tarefas = []
    for i in range(workers):
        ini = i * tamanho
        fim = (i + 1) * tamanho if i < workers - 1 else MAX
        tarefas.append((ini, fim, target))

    inicio = time.time()

    c = Value('i', 0)
    l = Lock()

    with Pool(workers, initializer=init_globals, initargs=(c,l)) as pool:
        for res in pool.imap_unordered(worker, tarefas):
            if res:
                pool.terminate()
                tempo = time.time() - inicio
                print("Senha encontrada:", res)
                print("Tempo:", tempo)
                return tempo

    return time.time() - inicio


if __name__ == "__main__":

    HASH = "ca6ae33116b93e57b87810a27296fc36"

    cenarios = [1,2,4,8,12]
    tempos = {}

    for w in cenarios:
        print("\nExecutando com", w, "workers")
        tempos[w] = quebrar_md5(HASH, w)

    print("\nWorkers | Tempo (s) | Speedup | Eficiência (%)")
    print("-"*46)

    base = tempos[1]

    for w in cenarios:
        t = tempos[w]
        speedup = base / t
        eficiencia = (speedup / w) * 100
        print(f"{w:^7} | {t:^9.2f} | {speedup:^7.2f} | {eficiencia:^13.1f}%")