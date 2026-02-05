from paddleocr import PaddleOCR
import cv2
from matplotlib import pyplot as plt

ocr = PaddleOCR(use_angle_cls=True , lang ='es')
imgpath= r"C:\Users\Marius\Downloads\NO_ocr\debug_vision\1_original.png"
img = cv2.imread(imgpath)

plt.figure()
plt.imshow(img)
plt.show()
result = ocr.ocr(img, cls=True)
print(result[0][1][1])