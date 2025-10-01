'''Django Template Style Comments'''
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton, QLabel, QFileDialog,
    QRadioButton, QGroupBox, QHBoxLayout, QLineEdit, QMessageBox
)
from PyQt6.QtCore import Qt, QStandardPaths, QSettings # QSettings import
import sys
from ui_elements import DropArea
from image_processor import ImageProcessor
import os


class ImageResizerApp(QWidget):
    def __init__(self):
        super().__init__()
        
        self.settings = QSettings("MyCompany", "숨고 이미지 리사이저") # QSettings 인스턴스 생성 (레지스트리 사용)

        self.image_processor = ImageProcessor()  # ImageProcessor 인스턴스 생성
        self.selected_files = []  # 선택된 파일 목록을 저장
        
        # 기본 출력 디렉토리: 바탕화면
        default_desktop_path = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DesktopLocation)
        self.output_directory = self.settings.value("output_directory", default_desktop_path, str) # 저장된 경로 로드

        os.makedirs(self.output_directory, exist_ok=True) # 디렉토리가 없으면 생성
        self.setWindowTitle("숨고 이미지 리사이저")
        self.setGeometry(100, 100, 800, 600)
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout()

        self.drop_area = DropArea(self)
        self.drop_area.file_dropped.connect(self.process_files)  # 시그널 연결
        main_layout.addWidget(self.drop_area)

        select_file_button = QPushButton("파일 선택", self)
        select_file_button.clicked.connect(self.open_file_dialog)
        main_layout.addWidget(select_file_button)

        # 저장 폴더 선택
        save_dir_layout = QHBoxLayout()
        select_save_dir_button = QPushButton("저장 폴더 선택", self)
        select_save_dir_button.clicked.connect(self.open_save_directory_dialog)
        save_dir_layout.addWidget(select_save_dir_button)

        self.output_dir_label = QLabel(f"저장 폴더: {self.output_directory}", self)
        save_dir_layout.addWidget(self.output_dir_label)
        main_layout.addLayout(save_dir_layout)

        # 리사이징 옵션 그룹
        resize_options_group = QGroupBox("리사이징 옵션")
        resize_options_layout = QVBoxLayout()

        self.auto_resize_radio = QRadioButton("자동 최소 요건 충족", self)
        self.auto_resize_radio.setChecked(True)  # 기본 선택
        self.one_to_one_radio = QRadioButton("1:1 리사이즈 (정사각형)", self)
        self.original_ratio_radio = QRadioButton("원본 비율 리사이즈", self)
        self.custom_resize_radio = QRadioButton("사용자 지정 리사이즈", self)

        resize_options_layout.addWidget(self.auto_resize_radio)
        resize_options_layout.addWidget(self.one_to_one_radio)
        resize_options_layout.addWidget(self.original_ratio_radio)
        resize_options_layout.addWidget(self.custom_resize_radio)

        # 사용자 지정 리사이즈 입력 필드
        self.custom_width_input = QLineEdit(self)
        self.custom_width_input.setPlaceholderText("가로 (px)")
        self.custom_height_input = QLineEdit(self)
        self.custom_height_input.setPlaceholderText("세로 (px)")

        custom_input_layout = QHBoxLayout()
        custom_input_layout.addWidget(QLabel("가로:"))
        custom_input_layout.addWidget(self.custom_width_input)
        custom_input_layout.addWidget(QLabel("세로:"))
        custom_input_layout.addWidget(self.custom_height_input)

        resize_options_layout.addLayout(custom_input_layout)
        resize_options_group.setLayout(resize_options_layout)
        main_layout.addWidget(resize_options_group)

        resize_button = QPushButton("이미지 리사이즈", self)
        resize_button.clicked.connect(self.resize_image)
        main_layout.addWidget(resize_button)

        self.status_label = QLabel("", self)
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.status_label)

        self.setLayout(main_layout)

    def open_save_directory_dialog(self):
        directory = QFileDialog.getExistingDirectory(self, "저장 폴더 선택", self.output_directory)
        if directory:
            self.output_directory = directory
            self.output_dir_label.setText(f"저장 폴더: {self.output_directory}")
            self.settings.setValue("output_directory", self.output_directory) # 설정 저장

    def open_file_dialog(self):
        filenames, _ = QFileDialog.getOpenFileNames(self, "이미지 파일 선택", "", "Image Files (*.jpg *.png)")
        if filenames:
            self.process_files(filenames)

    def process_files(self, file_paths):
        self.selected_files = file_paths
        self.status_label.setText(f"{len(file_paths)}개의 파일이 선택되었습니다. 리사이즈 버튼을 눌러주세요.")

    def resize_image(self):
        if not self.selected_files:
            QMessageBox.warning(self, "경고", "먼저 이미지를 선택하거나 드래그 앤 드롭해주세요.")
            return

        self.status_label.setText("리사이징 시작...")
        resize_type = "auto"
        target_width = None
        target_height = None

        if self.one_to_one_radio.isChecked():
            resize_type = "1:1"
        elif self.original_ratio_radio.isChecked():
            resize_type = "original_ratio"
            if self.custom_width_input.text():
                try:
                    target_width = int(self.custom_width_input.text())
                except ValueError:
                    QMessageBox.warning(self, "경고", "유효한 가로 값을 입력해주세요.")
                    return
            if self.custom_height_input.text():
                try:
                    target_height = int(self.custom_height_input.text())
                except ValueError:
                    QMessageBox.warning(self, "경고", "유효한 세로 값을 입력해주세요.")
                    return
        elif self.custom_resize_radio.isChecked():
            resize_type = "custom"
            try:
                target_width = int(self.custom_width_input.text())
                target_height = int(self.custom_height_input.text())
            except ValueError:
                QMessageBox.warning(self, "경고", "유효한 가로 및 세로 값을 입력해주세요.")
                return

        successful_resizes = 0
        for file_path in self.selected_files:
            try:
                output_path = self.image_processor.process_image(file_path, resize_type, target_width, target_height, self.output_directory)
                if output_path:
                    successful_resizes += 1
                    print(f"리사이징 완료: {file_path} -> {output_path}")
                else:
                    QMessageBox.warning(self, "오류", f"{file_path} 파일 리사이징에 실패했습니다.")
            except Exception as e:
                QMessageBox.warning(self, "오류", f"{file_path} 파일 처리 중 오류 발생: {e}")

        self.status_label.setText(f"총 {len(self.selected_files)}개 중 {successful_resizes}개 파일 리사이징 완료!")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    ex = ImageResizerApp()
    ex.show()
    sys.exit(app.exec())
