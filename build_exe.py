import PyInstaller.__main__
import os
import shutil

def build_exe():
    print("PyInstaller를 사용하여 .exe 빌드를 시작합니다...")

    # 빌드 전, 이전 빌드 흔적 제거
    if os.path.exists('build'):
        shutil.rmtree('build')
    if os.path.exists('dist'):
        shutil.rmtree('dist')
    
    spec_file_name = "숨고 이미지 리사이저.spec"
    if os.path.exists(spec_file_name):
        os.remove(spec_file_name)

    pyinstaller_args = [
        'main.py',
        '--noconfirm',
        '--onefile',
        '--windowed',
        '--name=숨고 이미지 리사이저',
        '--hidden-import=PyQt6.QtMultimedia',
        '--hidden-import=PyQt6.QtPrintSupport',
        '--hidden-import=PyQt6.QtGui',
        '--hidden-import=PyQt6.QtCore',
        '--hidden-import=PyQt6.QtWidgets',
        '--hidden-import=PIL',
        '--add-data=./image_processor.py;.',
        '--add-data=./ui_elements.py;.'
    ]

    icon_path = 'app_icon.ico'
    if os.path.exists(icon_path):
        print(f"아이콘 파일 '{icon_path}'을(를) 빌드에 포함합니다.")
        pyinstaller_args.append(f'--icon={icon_path}')
    else:
        print(f"아이콘 파일 '{icon_path}'을(를) 찾을 수 없습니다. 아이콘 없이 빌드를 진행합니다.")

    PyInstaller.__main__.run(pyinstaller_args)

    print("빌드가 완료되었습니다. dist 폴더에서 실행 파일을 확인하세요.")

if __name__ == '__main__':
    build_exe()
