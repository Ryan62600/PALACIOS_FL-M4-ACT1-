import os

RESET      = "\033[0m"
ORANGE_BG  = "\033[48;5;214m"
BLACK_FG   = "\033[30m"
BOLD       = "\033[1m"

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def draw_horizontal_table(requests_done, frame_history, pf_history, evicted_history, num_frames):
    col_count = len(requests_done)
    if col_count == 0: return

    separator = "+----------+" + ("----+" * col_count)
    header = "|          | " + " | ".join(requests_done) + " |"

    print(separator)
    print(header)
    print(separator)

    for f_idx in range(num_frames):
        row_parts = []
        for t in range(col_count):
            val = frame_history[t][f_idx]
            if val is None:
                row_parts.append("   ")
            else:
                was_evicted = (
                    t + 1 < col_count and
                    evicted_history[t + 1] is not None and
                    evicted_history[t + 1] == val and
                    frame_history[t + 1][f_idx] != val
                )
                if was_evicted:
                    row_parts.append(f"{ORANGE_BG}{BLACK_FG}{BOLD} {val} {RESET}")
                else:
                    row_parts.append(f" {val} ")
        print(f"| Frame {f_idx+1}  |" + "|".join(row_parts) + "|")

    pf_vals = ["*" if fault else " " for fault in pf_history]
    print(f"|    PF    | " + " | ".join(pf_vals) + " |")
    print(separator)

def main():
    clear_screen()
    print("FL-M4: ACT1 - LFU")
    print("Palacios, Ryan Paul J.\n")

    try:
        num_frames = int(input("Enter the number of frames: "))
        num_pages  = int(input("Enter the number of pages: "))
        num_req    = int(input("Enter the number of requested pages: "))
    except ValueError:
        return

    num_set    = [str(i) for i in range(num_pages)]
    letter_set = [chr(65 + i) for i in range(num_pages)]
    valid_pages = num_set + letter_set

    print("\nEnter the requested pages by inputting")
    print(f"Number Set: {' '.join(num_set)}")
    print("or")
    print(f"Letter Set: {' '.join(letter_set)}\n")

    requests = []
    while len(requests) < num_req:
        p = input(f"Enter page {len(requests)+1}/{num_req}: ").upper()
        if p in valid_pages:
            requests.append(p)
        else:
            print("Invalid input! Please try again.")

    current_frames   = [None] * num_frames
    frame_history    = []
    pf_history       = []
    evicted_history  = []
    requests_done    = []

    frame_freq      = [0]  * num_frames
    frame_load_time = [-1] * num_frames

    for time, req in enumerate(requests):
        is_fault = False
        evicted_page = None

        if req in current_frames:
            idx = current_frames.index(req)
            frame_freq[idx] += 1
            frame_load_time[idx] = time
        else:
            is_fault = True

            if None in current_frames:
                idx = current_frames.index(None)
                current_frames[idx] = req
                frame_freq[idx] = 1
                frame_load_time[idx] = time
            else:
                min_f = min(frame_freq)
                candidates = [i for i in range(num_frames) if frame_freq[i] == min_f]
                if len(candidates) > 1:
                    victim_idx = min(candidates, key=lambda x: frame_load_time[x])
                else:
                    victim_idx = candidates[0]

                evicted_page = current_frames[victim_idx]
                current_frames[victim_idx] = req
                frame_freq[victim_idx] = 1
                frame_load_time[victim_idx] = time

        requests_done.append(req)
        frame_history.append(list(current_frames))
        pf_history.append(is_fault)
        evicted_history.append(evicted_page)

        clear_screen()
        print("Requested Page List")
        for idx, r in enumerate(requests):
            print(f"Page {idx+1}: {r}")
        print()
        draw_horizontal_table(requests_done, frame_history, pf_history, evicted_history, num_frames)

        if len(requests_done) < num_req:
            input("\nPress enter to continue...")

    print(f"\nPage fault: {sum(pf_history)}")
    print(f"Page hit: {num_req - sum(pf_history)}")

if __name__ == "__main__":
    main()