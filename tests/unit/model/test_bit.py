from schedule.model.bitmap_tools import get_bmp, MAX_WEEK

bmp = 1040384
print(f"Bitmap value : {bmp}")
print(f"Binary       : {bmp:0{MAX_WEEK}b}   ← 低位在前（第1周在最右边）")
print()
for week in range(1, MAX_WEEK + 1):
    free = get_bmp(bmp, week)
    print(f"Week {week:2d} : {'无课' if free else '有课'}")