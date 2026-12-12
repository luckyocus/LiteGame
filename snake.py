"""运行 python snake.py 开始游戏。"""

import random
import tkinter as tk
from collections import deque


UP, DOWN, LEFT, RIGHT = (0, -1), (0, 1), (-1, 0), (1, 0)
KEYS = {
    "up": UP, "down": DOWN, "left": LEFT, "right": RIGHT,
    "w": UP, "s": DOWN, "a": LEFT, "d": RIGHT,
}


class SnakeGame:
    def __init__(self, width=24, height=18):
        if width < 3 or height < 1:
            raise ValueError("棋盘至少需要 3 列、1 行")
        self.width, self.height = width, height
        self.reset()

    def reset(self):
        x, y = max(2, self.width // 2), self.height // 2
        self.snake = deque((x - i, y) for i in range(3))
        self.direction = RIGHT
        self.turns = deque()
        self.score = 0
        self.state = "ready"
        self._place_food()

    def _place_food(self):
        occupied = set(self.snake)
        free = [(x, y) for y in range(self.height)
                for x in range(self.width) if (x, y) not in occupied]
        self.food = random.choice(free) if free else None
        if not free:
            self.state = "won"

    def turn(self, direction):
        if self.state not in ("ready", "running") or len(self.turns) >= 2:
            return
        # 相对上一次排队的方向判断，每步只执行一次转向。
        dx, dy = self.turns[-1] if self.turns else self.direction
        if direction == (-dx, -dy):
            return
        self.state = "running"
        if direction != (dx, dy):
            self.turns.append(direction)

    def toggle_pause(self):
        if self.state == "running":
            self.state = "paused"
        elif self.state in ("ready", "paused"):
            self.state = "running"

    def step(self):
        if self.state != "running":
            return
        if self.turns:
            self.direction = self.turns.popleft()
        dx, dy = self.direction
        x, y = self.snake[0]
        head = x + dx, y + dy
        growing = head == self.food
        # 未进食时尾格会在本步腾出。
        hits_body = head in self.snake and (growing or head != self.snake[-1])
        if hits_body or not (0 <= head[0] < self.width and 0 <= head[1] < self.height):
            self.state = "lost"
            return

        self.snake.appendleft(head)
        if growing:
            self.score += 1
            self._place_food()
        else:
            self.snake.pop()


class SnakeApp:
    CELL = 24
    MESSAGES = {
        "ready": "按方向键、WASD 或空格开始",
        "paused": "已暂停 · 按空格继续",
        "lost": "游戏结束 · 按 R 重开",
        "won": "填满棋盘，胜利！按 R 重开",
    }

    def __init__(self, root):
        self.root = root
        self.game = SnakeGame()
        root.title("贪吃蛇")
        root.resizable(False, False)
        root.configure(bg="#101827")
        self.score = tk.Label(root, bg="#101827", fg="#73efbd",
                              font=("Microsoft YaHei", 15, "bold"))
        self.score.pack(pady=10)
        self.width = self.game.width * self.CELL
        self.height = self.game.height * self.CELL
        self.board = tk.Canvas(root, width=self.width, height=self.height,
                               bg="#19263a", highlightthickness=0)
        self.board.pack(padx=16)
        tk.Label(root, text="方向键 / WASD 移动     空格 暂停或继续     R 重开",
                 bg="#101827", fg="#c4d3e8", font=("Microsoft YaHei", 11)).pack(pady=12)
        root.bind("<KeyPress>", self.on_key)
        self.draw()
        self.tick()

    def on_key(self, event):
        key = event.keysym.lower()
        if key in KEYS:
            self.game.turn(KEYS[key])
        elif key == "space":
            self.game.toggle_pause()
        elif key == "r":
            self.game.reset()
        else:
            return
        self.draw()

    def tick(self):
        if self.game.state == "running":
            self.game.step()
            self.draw()
        # 整个窗口只维护一个定时循环，重开时沿用它。
        self.root.after(135, self.tick)

    def draw(self):
        game, board, size = self.game, self.board, self.CELL
        self.score.config(text=f"贪吃蛇    ·    得分 {game.score}")
        board.delete("all")
        if game.food is not None:
            x, y = (v * size for v in game.food)
            board.create_oval(x + 3, y + 3, x + size - 3, y + size - 3,
                              fill="#ff786c", outline="")
        for i, (col, row) in enumerate(game.snake):
            x, y = col * size, row * size
            board.create_rectangle(x + 1, y + 1, x + size - 1, y + size - 1,
                                   fill="#c4fa87" if i == 0 else "#3bd5a0", outline="")
        if game.state in self.MESSAGES:
            y = self.height // 3
            board.create_rectangle(0, y - 25, self.width, y + 25,
                                   fill="#101827", outline="")
            board.create_text(self.width // 2, y, text=self.MESSAGES[game.state],
                              fill="white", font=("Microsoft YaHei", 14, "bold"))


if __name__ == "__main__":
    window = tk.Tk()
    SnakeApp(window)
    window.mainloop()
