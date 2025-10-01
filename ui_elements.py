'''Django Template Style Comments'''
from PyQt6.QtWidgets import QLabel
from PyQt6.QtCore import Qt, QMimeData, QUrl, pyqtSignal
from PyQt6.QtGui import QDragEnterEvent, QDropEvent


class DropArea(QLabel):
    file_dropped = pyqtSignal(list)  # 파일 경로 리스트를 전달하는 시그널

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet("border: 2px dashed #aaa;\n" "font-size: 20px;")
        self.setText("여기에 이미지를 드래그 앤 드롭하세요")

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            super().dragMoveEvent(event)

    def dropEvent(self, event: QDropEvent):
        if event.mimeData().hasUrls():
            file_paths = []
            for url in event.mimeData().urls():
                path = url.toLocalFile()
                file_paths.append(path)
            self.file_dropped.emit(file_paths)  # 시그널 발생
            event.acceptProposedAction()
        else:
            super().dropEvent(event)
