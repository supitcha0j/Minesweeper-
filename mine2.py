import cv2
import numpy as np
import random
import time

# กำหนดขนาดตารางและจำนวนระเบิด
width, height = 10, 10
num_mines = 10

# ฟังก์ชันสำหรับเริ่มต้นตารางเกม
def initialize_game(width, height, num_mines):
    grid = np.zeros((height, width), dtype=int)
    mines = set()

    while len(mines) < num_mines:
        x = random.randint(0, height - 1)
        y = random.randint(0, width - 1)
        if (x, y) not in mines:
            mines.add((x, y))
            grid[x][y] = -1  # -1 หมายถึงระเบิด

    # อัปเดตหมายเลขรอบๆ ระเบิด
    for (x, y) in mines:
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < height and 0 <= ny < width and grid[nx][ny] != -1:
                    grid[nx][ny] += 1

    return grid, mines

# ฟังก์ชันฟลัดฟิลล์เพื่อเผยให้เห็นช่อง
def flood_fill(grid, revealed, x, y):
    if revealed[x][y] or grid[x][y] == -1:
        return

    revealed[x][y] = True

    if grid[x][y] == 0:  # ถ้าช่องว่างให้ฟลัดฟิลล์ช่องข้างเคียง
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < height and 0 <= ny < width:
                    flood_fill(grid, revealed, nx, ny)

def draw_seven_segment(img, number, position):
    # กำหนดสีสำหรับแต่ละส่วนของ seven segment
    color = (255, 255, 0)  # สีเหลือง
    segments = [
        [(1, 0), (2, 0)],  # A
        [(0, 1), (0, 2)],  # B
        [(0, 2), (1, 2)],  # C
        [(2, 0), (2, 1)],  # D
        [(1, 1), (2, 1)],  # E
        [(2, 0), (2, 1)],  # F
        [(1, 0), (2, 1)],  # G
    ]

    # ปรับขนาดและตำแหน่ง
    pos_offset = np.array(position) * 20  # ขยายขนาด

    # วาดแต่ละเซ็กเมนต์ของตัวเลข
    segment_map = {
        0: [0, 1, 2, 3, 4, 5],  # A, B, C, D, E, F
        1: [1, 2],              # B, C
        2: [0, 1, 3, 4, 6],     # A, B, D, E, G
        3: [0, 1, 2, 3, 6],     # A, B, C, D, G
        4: [1, 2, 5, 6],        # B, C, F, G
        5: [0, 2, 3, 4, 6],     # A, C, D, E, G
        6: [0, 2, 3, 4, 5, 6],  # A, C, D, E, F, G
        7: [0, 1, 2],           # A, B, C
        8: [0, 1, 2, 3, 4, 5, 6], # A, B, C, D, E, F, G
        9: [0, 1, 2, 3, 5, 6],  # A, B, C, D, F, G
    }

    for segment in segment_map[number]:
        start_point = (int(pos_offset[1] * 10 + segments[segment][0][1] * 10), int(pos_offset[0] * 10 + segments[segment][0][0] * 10))
        end_point = (int(pos_offset[1] * 10 + segments[segment][1][1] * 10), int(pos_offset[0] * 10 + segments[segment][1][0] * 10))
        cv2.line(img, start_point, end_point, color, 8)  # เพิ่มความหนาให้เส้น

# ฟังก์ชันเพื่อวาดตาราง
def draw_grid(grid, revealed, flags, lost, won, remaining_mines, elapsed_time):
    img = np.zeros((height * 40, width * 40, 3), dtype=np.uint8)
    for i in range(height):
        for j in range(width):
            if revealed[i][j]:
                if grid[i][j] == -1:
                    img[i * 40:(i + 1) * 40, j * 40:(j + 1) * 40] = bomb_image
                else:
                    cv2.rectangle(img, (j * 40, i * 40), ((j + 1) * 40, (i + 1) * 40), (200, 200, 200), -1)
                    if grid[i][j] > 0:
                        cv2.putText(img, str(grid[i][j]), (j * 40 + 15, i * 40 + 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
            else:
                cv2.rectangle(img, (j * 40, i * 40), ((j + 1) * 40, (i + 1) * 40), (100, 100, 100), -1)

            # วาดธง
            if flags[i][j]:
                img[i * 40:(i + 1) * 40, j * 40:(j + 1) * 40] = clicked_image

    # วาดเส้นตาราง
    for i in range(1, height):
        cv2.line(img, (0, i * 40), (width * 40, i * 40), (0, 0, 0), 2)
    for j in range(1, width):
        cv2.line(img, (j * 40, 0), (j * 40, height * 40), (0, 0, 0), 2)

    # แสดงจำนวนระเบิดที่เหลือ
    cv2.putText(img, 'Remaining Mines:', (10, height * 40 - 80), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    for i, digit in enumerate(str(remaining_mines)):
        draw_seven_segment(img, int(digit), (0, i + 1))

    # แสดงเวลาที่ใช้ไป
    cv2.putText(img, 'Time:', (10, height * 40 - 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    for i, digit in enumerate(str(elapsed_time)):
        draw_seven_segment(img, int(digit), (1, i + 1))

    # แสดงข้อความเมื่อเกมจบ
    if lost:
        cv2.putText(img, 'You Lost !! TT', (width * 20 - 120, height * 20), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 0, 0), 3)
    elif won:
        cv2.putText(img, 'You Won !! :)', (width * 20 - 120, height * 20), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 3)

    return img

# ตัวแปรเพื่อเก็บสถานะของเซลล์ที่ถูกเปิดเผย, ธง, และสถานะของเกม
revealed = np.zeros((height, width), dtype=bool)
flags = np.zeros((height, width), dtype=bool)
game_lost = False
game_won = False

# โหลดภาพที่ใช้แทนธง
clicked_image = cv2.imread('img/flag.png')  # เปลี่ยนเป็นชื่อไฟล์และ path ที่ถูกต้อง
clicked_image = cv2.resize(clicked_image, (40, 40))

# โหลดภาพที่ใช้แทนระเบิด
bomb_image = cv2.imread('img/bomb.png')  # เปลี่ยนเป็นชื่อไฟล์และ path ที่ถูกต้อง
bomb_image = cv2.resize(bomb_image, (40, 40))

# ฟังก์ชันเพื่อจัดการเหตุการณ์คลิกเมาส์
def mouse_callback(event, x, y, mouse_flags, param):
    global game_lost, game_won, grid, revealed, flags, num_mines, start_time, remaining_mines
    
    if game_lost or game_won:  # ไม่อนุญาตให้คลิกเมื่อเกมจบ
        if event == cv2.EVENT_LBUTTONDOWN:
            # เริ่มเกมใหม่ถ้าคลิกหลังจากแพ้หรือชนะ
            grid, mines = initialize_game(width, height, num_mines)
            revealed.fill(False)
            flags.fill(False)
            game_lost = False
            game_won = False
            remaining_mines = num_mines
            start_time = time.time()
        return
    
    row = y // 40
    col = x // 40

    if 0 <= row < height and 0 <= col < width:
        if event == cv2.EVENT_LBUTTONDOWN:  # คลิกซ้าย
            if not revealed[row][col]:  # คลิกที่ช่องที่ไม่ถูกเปิดเผย
                if grid[row][col] == -1:
                    game_lost = True  # ตั้งค่าสถานะเกมจบ
                else:
                    flood_fill(grid, revealed, row, col)  # เผยช่อง

                # ตรวจสอบการชนะ
                if np.all(revealed[~np.isin(grid, [-1])]):
                    game_won = True

        elif event == cv2.EVENT_RBUTTONDOWN:  # คลิกขวา
            if not revealed[row][col]:  # ปักธงในช่องที่ไม่ถูกเปิดเผย
                flags[row][col] = not flags[row][col]  # เปลี่ยนสถานะธง
                if flags[row][col]:
                    remaining_mines -= 1 if grid[row][col] == -1 else 0
                else:
                    remaining_mines += 1 if grid[row][col] == -1 else 0

# ฟังก์ชันเพื่อแสดงเวลาที่ใช้ไป
def display_time(start_time):
    elapsed_time = int(time.time() - start_time)
    return elapsed_time

# ตั้งค่าการ callback ของเมาส์
cv2.namedWindow('Minesweeper')
cv2.setMouseCallback('Minesweeper', mouse_callback)

# เริ่มเกม
grid, mines = initialize_game(width, height, num_mines)
remaining_mines = num_mines  # จำนวนระเบิดที่เหลือ
start_time = time.time()

# วนลูปหลักของเกม
while True:
    elapsed_time = display_time(start_time)
    img = draw_grid(grid, revealed, flags, game_lost, game_won, remaining_mines, elapsed_time)

    cv2.imshow('Minesweeper', img)

    if cv2.waitKey(1) == 27:  # กด Escape เพื่อออก
        break

cv2.destroyAllWindows()
