'''Django Template Style Comments'''
from PIL import Image
import os

class ImageProcessor:
    def __init__(self):
        self.min_dim = 600
        self.max_dim = 5000
        self.max_file_size_mb = 4

    def _check_dimensions(self, width, height):
        if not (self.min_dim <= width <= self.max_dim and self.min_dim <= height <= self.max_dim):
            return False
        return True

    def _check_file_size(self, image_path):
        if os.path.getsize(image_path) > self.max_file_size_mb * 1024 * 1024:
            return False
        return True

    def process_image(self, image_path, resize_type, target_width=None, target_height=None, output_directory=None):
        try:
            img = Image.open(image_path)
            original_width, original_height = img.size

            # 최소 요구 사항 충족 (자동 확대)
            if not self._check_dimensions(original_width, original_height):
                if original_width < self.min_dim or original_height < self.min_dim:
                    # 원본 비율 유지하면서 최소 600px 충족
                    if original_width < original_height:
                        new_height = int(self.min_dim * original_height / original_width)
                        new_width = self.min_dim
                    else:
                        new_width = int(self.min_dim * original_width / original_height)
                        new_height = self.min_dim
                    img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                    original_width, original_height = img.size

            if resize_type == "1:1":
                # 1:1 리사이즈 (정사각형)
                size = max(original_width, original_height)
                img = img.resize((size, size), Image.Resampling.LANCZOS)
            elif resize_type == "original_ratio":
                # 원본 비율 리사이즈
                if target_width and target_height:
                    # 사용자가 가로세로를 모두 지정한 경우, 비율 유지하면서 최대한 맞춤
                    ratio = min(target_width / original_width, target_height / original_height)
                    new_width = int(original_width * ratio)
                    new_height = int(original_height * ratio)
                    img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                elif target_width:
                    new_height = int(original_height * (target_width / original_width))
                    img = img.resize((target_width, new_height), Image.Resampling.LANCZOS)
                elif target_height:
                    new_width = int(original_width * (target_height / original_height))
                    img = img.resize((new_width, target_height), Image.Resampling.LANCZOS)
            elif resize_type == "custom":
                # 사용자 지정 가로/세로 리사이즈
                if target_width and target_height:
                    img = img.resize((target_width, target_height), Image.Resampling.LANCZOS)

            # 최종적으로 최대/최소 사이즈 제한 및 4MB 제한 준수
            current_width, current_height = img.size
            if not self._check_dimensions(current_width, current_height):
                if current_width > self.max_dim or current_height > self.max_dim:
                    # 최대 5000px 초과 시 비율 유지하며 축소
                    if current_width > current_height:
                        new_width = self.max_dim
                        new_height = int(self.max_dim * current_height / current_width)
                    else:
                        new_height = self.max_dim
                        new_width = int(self.max_dim * current_width / current_height)
                    img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

            # 파일 크기 제한을 위한 압축 (품질 조정)
            if output_directory:
                base_name = os.path.basename(image_path)
                name, ext = os.path.splitext(base_name)
                output_file_name = f"{name}_resized{ext}"
                output_path = os.path.join(output_directory, output_file_name)
            else:
                output_path = image_path.replace(".", "_resized.")

            quality = 90
            img.save(output_path, quality=quality)
            while not self._check_file_size(output_path) and img.format in ["JPEG", "PNG"]:
                quality = max(10, quality - 10)
                img.save(output_path, quality=quality)
                if quality == 10:
                    break

            return output_path
        except Exception as e:
            print(f"이미지 처리 중 오류 발생: {e}")
            return None
