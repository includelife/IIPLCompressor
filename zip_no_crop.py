# -*- coding: utf-8 -*-
import cv2
import numpy
import os,sys
import zipfile
import tempfile
import shutil 
import iipl_head
import subprocess


def resource_path(relative_path):
    if hasattr(sys,'_MEIPASS'):
        base_path = sys._MEIPASS
    else:
        base_path = os.abspath('.')
    return os.path.join(base_path,relative_path)

#中文路径问题
reload(sys)
sys.setdefaultencoding('utf-8')

MIDDLE_PROCESS_DEBUG = False

COMPRESS_PORT_IMG = True

GENERATE_GRAY_PORT_IMG = not COMPRESS_PORT_IMG
GENERATE_BINARY_PORT_IMG = not GENERATE_GRAY_PORT_IMG


KEEP_TMP_FILE = False

CROP_CV_IMG_NAME = 'crop_cv.png'
CROP_PORT_IMG_NAME ='crop_portrait.jpg'



# input: image path
# output: .iipl (.zip) file with same name containing: 
#     crop_cv.png
def compress_cv_with_image(img_path, out_path, level):
    if level not in ('-o1', '-o4', '-o7'):
        raise ValueError('Unsupported compression level')
    if not isinstance(img_path, unicode):
        img_path = img_path.decode('utf-8')
    if not isinstance(out_path, unicode):
        out_path = out_path.decode('utf-8')
    if not os.path.isfile(img_path):
        raise ValueError('Input image does not exist')

    output_directory = os.path.dirname(os.path.abspath(out_path))
    tmp_folder = tempfile.mkdtemp(prefix='iipl-', dir=output_directory)
    try:
        img_gray = cv2.imread(img_path.encode('gbk'), 0)
        if img_gray is None:
            raise ValueError('Could not read the input image')
        img_bin = cv2.adaptiveThreshold(
            img_gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 15, 7)
        png_path = os.path.join(tmp_folder, CROP_CV_IMG_NAME)
        if not cv2.imwrite(png_path.encode('gbk'), img_bin, [cv2.IMWRITE_PNG_COMPRESSION, 9]):
            raise IOError('Could not write the temporary image')

        optipng_path = resource_path(os.path.join('res', 'optipng.exe'))
        subprocess.check_call([optipng_path, level, png_path.encode('gbk')])

        image_path = os.path.join(tmp_folder, 'crop_cv.iipl')
        os.rename(png_path, image_path)
        iipl_head.add_head(image_path)

        with zipfile.ZipFile(out_path + '.iipl', 'w', zipfile.ZIP_DEFLATED) as archive:
            archive.write(image_path, 'crop_cv.iipl')
    finally:
        if not KEEP_TMP_FILE:
            shutil.rmtree(tmp_folder)


def test():
    img_path = './cv1.jpg'
    compress_cv_with_image(img_path)

if __name__ == '__main__':
    # test()

    if len(sys.argv) < 2:
        print 'usage: python zip.py image_path.jpg'
    else:
        compress_cv_with_image(sys.argv[1])
