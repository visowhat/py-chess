import pygame
import sys

# 初始化 pygame
pygame.init()

# 创建一个窗口
screen = pygame.display.set_mode((400, 300))
pygame.display.set_caption("pygame-ce 测试")

# 设置颜色
WHITE = (255, 255, 255)
BLUE = (100, 150, 255)

# 主循环
running = True
clock = pygame.time.Clock()

print(f"pygame-ce 版本: {pygame.version.ver}")
print("窗口已创建！按关闭按钮或 ESC 键退出")

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
    
    # 填充背景
    screen.fill(BLUE)
    
    # 绘制一个白色圆形
    pygame.draw.circle(screen, WHITE, (200, 150), 50)
    
    # 更新显示
    pygame.display.flip()
    clock.tick(60)  # 60 FPS

pygame.quit()
sys.exit()
