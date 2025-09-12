import torch
import comfy.utils
import folder_paths
import numpy as np
from PIL import Image
import os

class ImageStitcher:
    def __init__(self):
        self.output_dir = folder_paths.get_output_directory()
        self.type = "output"
        self.prefix_append = ""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image1": ("IMAGE",),
                "layout": (["horizontal", "vertical", "2x2_grid"], {"default": "horizontal"}),
                "spacing": ("INT", {"default": 0, "min": 0, "max": 100, "step": 1}),
                "spacing_color": (["white", "black", "transparent"], {"default": "white"}),
                "preserve_dimensions": (["enabled", "disabled"], {"default": "enabled"}),
                "grid_mode": (["original_size", "adjusted_size"], {"default": "original_size"}),
                "filename_prefix": ("STRING", {"default": "stitched_image"}),
            },
            "optional": {
                "image2": ("IMAGE",),
                "image3": ("IMAGE",),
                "image4": ("IMAGE",),
            }
        }

    RETURN_TYPES = ("IMAGE",)
    FUNCTION = "stitch_images"
    CATEGORY = "ISK"

    def stitch_images(self, image1, layout, spacing, spacing_color, preserve_dimensions, grid_mode, filename_prefix, image2=None, image3=None, image4=None):
        # Collect all provided images
        images = [image1]
        if image2 is not None:
            images.append(image2)
        if image3 is not None:
            images.append(image3)
        if image4 is not None:
            images.append(image4)
        
        # Choose between dynamic canvas sizing (preserve dimensions) or legacy normalization
        if preserve_dimensions == "enabled":
            # Use dynamic canvas sizing to preserve native dimensions
            combined_tensor = self.create_composite_canvas(images, layout, spacing, spacing_color)
        else:
            # Use legacy normalization methods
            if layout == "horizontal":
                combined_tensor = self._stitch_horizontal(images, spacing, spacing_color)
            elif layout == "vertical":
                combined_tensor = self._stitch_vertical(images, spacing, spacing_color)
            elif layout == "2x2_grid":
                # For 2x2 grid, choose between original size preservation or adjusted size
                if grid_mode == "original_size":
                    combined_tensor = self._stitch_grid_original_size(images, spacing, spacing_color)
                else:  # adjusted_size
                    combined_tensor = self._stitch_grid(images, spacing, spacing_color)
        
        # Save the combined image as PNG
        saved_image = self._save_and_reload_image(combined_tensor, filename_prefix)
        return (saved_image,)
    
    def _stitch_horizontal(self, images, spacing, spacing_color):
        """Stitch images horizontally"""
        if len(images) == 1:
            return images[0]
        
        # Normalize all images to the same height
        max_height = max(img.shape[1] for img in images)
        normalized_images = []
        
        for img in images:
            if img.shape[1] != max_height:
                # Resize to match max height while maintaining aspect ratio
                aspect_ratio = img.shape[2] / img.shape[1]
                new_width = int(max_height * aspect_ratio)
                img_permuted = img.permute(0, 3, 1, 2)
                resized = comfy.utils.common_upscale(img_permuted, new_width, max_height, "lanczos", "disabled")
                img = resized.permute(0, 2, 3, 1)
            normalized_images.append(img)
        
        # Create spacing if needed
        spacing_tensor = None
        if spacing > 0:
            spacing_color_val = self._get_spacing_color(spacing_color, normalized_images[0].device, normalized_images[0].dtype)
            spacing_tensor = torch.full(
                (normalized_images[0].shape[0], max_height, spacing, normalized_images[0].shape[3]),
                spacing_color_val,
                device=normalized_images[0].device,
                dtype=normalized_images[0].dtype
            )
        
        # Concatenate images with spacing
        result_images = []
        for i, img in enumerate(normalized_images):
            result_images.append(img)
            if i < len(normalized_images) - 1 and spacing_tensor is not None:
                result_images.append(spacing_tensor)
        
        return torch.cat(result_images, dim=2)
    
    def _stitch_vertical(self, images, spacing, spacing_color):
        """Stitch images vertically"""
        if len(images) == 1:
            return images[0]
        
        # Normalize all images to the same width
        max_width = max(img.shape[2] for img in images)
        normalized_images = []
        
        for img in images:
            if img.shape[2] != max_width:
                # Resize to match max width while maintaining aspect ratio
                aspect_ratio = img.shape[2] / img.shape[1]
                new_height = int(max_width / aspect_ratio)
                img_permuted = img.permute(0, 3, 1, 2)
                resized = comfy.utils.common_upscale(img_permuted, max_width, new_height, "lanczos", "disabled")
                img = resized.permute(0, 2, 3, 1)
            normalized_images.append(img)
        
        # Create spacing if needed
        spacing_tensor = None
        if spacing > 0:
            spacing_color_val = self._get_spacing_color(spacing_color, normalized_images[0].device, normalized_images[0].dtype)
            spacing_tensor = torch.full(
                (normalized_images[0].shape[0], spacing, max_width, normalized_images[0].shape[3]),
                spacing_color_val,
                device=normalized_images[0].device,
                dtype=normalized_images[0].dtype
            )
        
        # Concatenate images with spacing
        result_images = []
        for i, img in enumerate(normalized_images):
            result_images.append(img)
            if i < len(normalized_images) - 1 and spacing_tensor is not None:
                result_images.append(spacing_tensor)
        
        return torch.cat(result_images, dim=1)
    
    def _stitch_grid(self, images, spacing, spacing_color):
        """Stitch images in a 2x2 grid"""
        if len(images) == 1:
            return images[0]
        
        # Pad with empty images if we have less than 4
        while len(images) < 4:
            # Create a transparent/white image with the same dimensions as the first image
            empty_img = torch.zeros_like(images[0])
            if spacing_color == "white":
                empty_img = torch.ones_like(images[0])
            images.append(empty_img)
        
        # Take only first 4 images
        images = images[:4]
        
        # Normalize all images to the same size (use the size of the first image)
        target_height = images[0].shape[1]
        target_width = images[0].shape[2]
        normalized_images = []
        
        for img in images:
            if img.shape[1] != target_height or img.shape[2] != target_width:
                img_permuted = img.permute(0, 3, 1, 2)
                resized = comfy.utils.common_upscale(img_permuted, target_width, target_height, "lanczos", "disabled")
                img = resized.permute(0, 2, 3, 1)
            normalized_images.append(img)
        
        # Create spacing if needed
        spacing_tensor = None
        if spacing > 0:
            spacing_color_val = self._get_spacing_color(spacing_color, normalized_images[0].device, normalized_images[0].dtype)
            spacing_tensor = torch.full(
                (normalized_images[0].shape[0], target_height, spacing, normalized_images[0].shape[3]),
                spacing_color_val,
                device=normalized_images[0].device,
                dtype=normalized_images[0].dtype
            )
        
        # Arrange in 2x2 grid
        # Top row: images[0] and images[1]
        top_row = [normalized_images[0]]
        if spacing_tensor is not None:
            top_row.append(spacing_tensor)
        top_row.append(normalized_images[1])
        top_row_result = torch.cat(top_row, dim=2)
        
        # Bottom row: images[2] and images[3]
        bottom_row = [normalized_images[2]]
        if spacing_tensor is not None:
            bottom_row.append(spacing_tensor)
        bottom_row.append(normalized_images[3])
        bottom_row_result = torch.cat(bottom_row, dim=2)
        
        # Add vertical spacing between rows if needed
        if spacing > 0:
            vertical_spacing = torch.full(
                (normalized_images[0].shape[0], spacing, top_row_result.shape[2], normalized_images[0].shape[3]),
                spacing_color_val,
                device=normalized_images[0].device,
                dtype=normalized_images[0].dtype
            )
            return torch.cat([top_row_result, vertical_spacing, bottom_row_result], dim=1)
        else:
            return torch.cat([top_row_result, bottom_row_result], dim=1)
    
    def _stitch_grid_original_size(self, images, spacing, spacing_color):
        """Stitch images in a 2x2 grid preserving original sizes"""
        if len(images) == 1:
            return images[0]
        
        # Pad with empty images if we have less than 4
        while len(images) < 4:
            # Create a transparent/white image with minimal dimensions
            empty_img = torch.zeros((1, 1, 1, images[0].shape[3]), device=images[0].device, dtype=images[0].dtype)
            if spacing_color == "white":
                empty_img = torch.ones((1, 1, 1, images[0].shape[3]), device=images[0].device, dtype=images[0].dtype)
            images.append(empty_img)
        
        # Take only first 4 images
        images = images[:4]
        
        # Calculate dimensions for each row and column (preserving original sizes)
        # Top row: images[0] and images[1]
        top_row_height = max(images[0].shape[1], images[1].shape[1])
        top_row_width = images[0].shape[2] + images[1].shape[2]
        if spacing > 0:
            top_row_width += spacing
        
        # Bottom row: images[2] and images[3]
        bottom_row_height = max(images[2].shape[1], images[3].shape[1])
        bottom_row_width = images[2].shape[2] + images[3].shape[2]
        if spacing > 0:
            bottom_row_width += spacing
        
        # Canvas dimensions
        canvas_width = max(top_row_width, bottom_row_width)
        canvas_height = top_row_height + bottom_row_height
        if spacing > 0:
            canvas_height += spacing
        
        # Create canvas with exact dimensions needed
        device = images[0].device
        dtype = images[0].dtype
        channels = images[0].shape[3]
        canvas = torch.zeros((1, canvas_height, canvas_width, channels), device=device, dtype=dtype)
        
        # Set background color if not transparent
        if spacing_color != "transparent":
            spacing_color_val = self._get_spacing_color(spacing_color, device, dtype)
            canvas.fill_(spacing_color_val)
        
        # Position images in 2x2 grid preserving original sizes
        current_y = 0
        
        # Top row: images[0] and images[1]
        current_x = 0
        for i in range(2):
            img = images[i]
            img_height = img.shape[1]
            img_width = img.shape[2]
            
            # Center image vertically within top row
            y_offset = current_y + (top_row_height - img_height) // 2
            
            # Place image
            canvas[0, y_offset:y_offset+img_height, current_x:current_x+img_width] = img[0]
            
            # Move to next position
            current_x += img_width
            if i == 0 and spacing > 0:
                current_x += spacing
        
        # Move to bottom row
        current_y += top_row_height
        if spacing > 0:
            current_y += spacing
        
        # Bottom row: images[2] and images[3]
        current_x = 0
        for i in range(2, 4):
            img = images[i]
            img_height = img.shape[1]
            img_width = img.shape[2]
            
            # Center image vertically within bottom row
            y_offset = current_y + (bottom_row_height - img_height) // 2
            
            # Place image
            canvas[0, y_offset:y_offset+img_height, current_x:current_x+img_width] = img[0]
            
            # Move to next position
            current_x += img_width
            if i == 2 and spacing > 0:
                current_x += spacing
        
        return canvas
    
    def _get_spacing_color(self, color_name, device, dtype):
        """Get the color value for spacing"""
        if color_name == "white":
            return torch.tensor(1.0, device=device, dtype=dtype)
        elif color_name == "black":
            return torch.tensor(0.0, device=device, dtype=dtype)
        else:  # transparent
            return torch.tensor(0.0, device=device, dtype=dtype)
    
    def create_composite_canvas(self, images, layout, spacing, spacing_color):
        """
        Create a dynamic canvas that preserves native image dimensions.
        Calculates exact canvas size needed without forcing uniform dimensions.
        
        Benefits over legacy normalization:
        - Preserves native resolution (no pixel loss from resizing)
        - Canvas dimensions match actual content (no wasted space)
        - Final file size = sum of original image sizes
        - No distortion from forced aspect ratio changes
        """
        if len(images) == 1:
            return images[0]
        
        # Get device and dtype from first image
        device = images[0].device
        dtype = images[0].dtype
        channels = images[0].shape[3]
        
        if layout == "horizontal":
            return self._create_horizontal_canvas(images, spacing, spacing_color, device, dtype, channels)
        elif layout == "vertical":
            return self._create_vertical_canvas(images, spacing, spacing_color, device, dtype, channels)
        elif layout == "2x2_grid":
            return self._create_grid_canvas(images, spacing, spacing_color, device, dtype, channels)
    
    def _create_horizontal_canvas(self, images, spacing, spacing_color, device, dtype, channels):
        """Create horizontal canvas with native dimensions"""
        # Calculate total width needed (sum of all image widths + spacing)
        total_width = sum(img.shape[2] for img in images)
        if spacing > 0 and len(images) > 1:
            total_width += spacing * (len(images) - 1)
        
        # Find max height across all images
        max_height = max(img.shape[1] for img in images)
        
        # Create canvas with exact dimensions needed
        canvas = torch.zeros((1, max_height, total_width, channels), device=device, dtype=dtype)
        
        # Set background color if not transparent
        if spacing_color != "transparent":
            spacing_color_val = self._get_spacing_color(spacing_color, device, dtype)
            canvas.fill_(spacing_color_val)
        
        # Position images at their native scale
        current_x = 0
        for i, img in enumerate(images):
            img_height = img.shape[1]
            img_width = img.shape[2]
            
            # Center image vertically if it's shorter than max height
            y_offset = (max_height - img_height) // 2
            
            # Place image at current position
            canvas[0, y_offset:y_offset+img_height, current_x:current_x+img_width] = img[0]
            
            # Move to next position
            current_x += img_width
            if i < len(images) - 1 and spacing > 0:
                current_x += spacing
        
        return canvas
    
    def _create_vertical_canvas(self, images, spacing, spacing_color, device, dtype, channels):
        """Create vertical canvas with native dimensions"""
        # Calculate total height needed (sum of all image heights + spacing)
        total_height = sum(img.shape[1] for img in images)
        if spacing > 0 and len(images) > 1:
            total_height += spacing * (len(images) - 1)
        
        # Find max width across all images
        max_width = max(img.shape[2] for img in images)
        
        # Create canvas with exact dimensions needed
        canvas = torch.zeros((1, total_height, max_width, channels), device=device, dtype=dtype)
        
        # Set background color if not transparent
        if spacing_color != "transparent":
            spacing_color_val = self._get_spacing_color(spacing_color, device, dtype)
            canvas.fill_(spacing_color_val)
        
        # Position images at their native scale
        current_y = 0
        for i, img in enumerate(images):
            img_height = img.shape[1]
            img_width = img.shape[2]
            
            # Center image horizontally if it's narrower than max width
            x_offset = (max_width - img_width) // 2
            
            # Place image at current position
            canvas[0, current_y:current_y+img_height, x_offset:x_offset+img_width] = img[0]
            
            # Move to next position
            current_y += img_height
            if i < len(images) - 1 and spacing > 0:
                current_y += spacing
        
        return canvas
    
    def _create_grid_canvas(self, images, spacing, spacing_color, device, dtype, channels):
        """Create 2x2 grid canvas with native dimensions"""
        # Pad with empty images if we have less than 4
        while len(images) < 4:
            # Create a transparent/white image with minimal dimensions
            empty_img = torch.zeros((1, 1, 1, channels), device=device, dtype=dtype)
            if spacing_color == "white":
                empty_img = torch.ones((1, 1, 1, channels), device=device, dtype=dtype)
            images.append(empty_img)
        
        # Take only first 4 images
        images = images[:4]
        
        # Calculate dimensions for each row and column
        # Top row: images[0] and images[1]
        top_row_height = max(images[0].shape[1], images[1].shape[1])
        top_row_width = images[0].shape[2] + images[1].shape[2]
        if spacing > 0:
            top_row_width += spacing
        
        # Bottom row: images[2] and images[3]
        bottom_row_height = max(images[2].shape[1], images[3].shape[1])
        bottom_row_width = images[2].shape[2] + images[3].shape[2]
        if spacing > 0:
            bottom_row_width += spacing
        
        # Canvas dimensions
        canvas_width = max(top_row_width, bottom_row_width)
        canvas_height = top_row_height + bottom_row_height
        if spacing > 0:
            canvas_height += spacing
        
        # Create canvas with exact dimensions needed
        canvas = torch.zeros((1, canvas_height, canvas_width, channels), device=device, dtype=dtype)
        
        # Set background color if not transparent
        if spacing_color != "transparent":
            spacing_color_val = self._get_spacing_color(spacing_color, device, dtype)
            canvas.fill_(spacing_color_val)
        
        # Position images in 2x2 grid
        current_y = 0
        
        # Top row: images[0] and images[1]
        current_x = 0
        for i in range(2):
            img = images[i]
            img_height = img.shape[1]
            img_width = img.shape[2]
            
            # Center image vertically within top row
            y_offset = current_y + (top_row_height - img_height) // 2
            
            # Place image
            canvas[0, y_offset:y_offset+img_height, current_x:current_x+img_width] = img[0]
            
            # Move to next position
            current_x += img_width
            if i == 0 and spacing > 0:
                current_x += spacing
        
        # Move to bottom row
        current_y += top_row_height
        if spacing > 0:
            current_y += spacing
        
        # Bottom row: images[2] and images[3]
        current_x = 0
        for i in range(2, 4):
            img = images[i]
            img_height = img.shape[1]
            img_width = img.shape[2]
            
            # Center image vertically within bottom row
            y_offset = current_y + (bottom_row_height - img_height) // 2
            
            # Place image
            canvas[0, y_offset:y_offset+img_height, current_x:current_x+img_width] = img[0]
            
            # Move to next position
            current_x += img_width
            if i == 2 and spacing > 0:
                current_x += spacing
        
        return canvas
    
    def _save_and_reload_image(self, image_tensor, filename_prefix):
        """Save the combined image as PNG and reload it as a proper IMAGE tensor"""
        # Get the output directory
        full_output_folder = self.output_dir
        
        # Generate filename
        filename = f"{filename_prefix}_stitched.png"
        filepath = os.path.join(full_output_folder, filename)
        
        # Convert tensor to PIL Image
        # Take only the first image from batch if there are multiple
        img_array = image_tensor[0].cpu().numpy()
        
        # Convert from 0-1 range to 0-255 range
        img_array = (img_array * 255).astype(np.uint8)
        
        # Handle different channel counts
        if img_array.shape[2] == 4:  # RGBA
            pil_image = Image.fromarray(img_array, 'RGBA')
        else:  # RGB
            pil_image = Image.fromarray(img_array, 'RGB')
        
        # Save as PNG
        pil_image.save(filepath, 'PNG')
        
        # Load the saved image
        loaded_image = Image.open(filepath)
        
        # Convert to RGB if it's RGBA (some models prefer RGB)
        if loaded_image.mode == 'RGBA':
            loaded_image = loaded_image.convert('RGB')
        
        # Convert to numpy array
        img_array = np.array(loaded_image).astype(np.float32) / 255.0
        
        # Convert to tensor with proper shape [batch_size, height, width, channels]
        img_tensor = torch.from_numpy(img_array)[None, ...]  # Add batch dimension
        
        return img_tensor


class CalculatorNode:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "number1": ("FLOAT", {"default": 0.0}),
                "number2": ("FLOAT", {"default": 0.0}),
                "operation": ("STRING", ),
                #"operation": (["+", "-", "*", "/", "%"], ),
            }
        }

    RETURN_TYPES = ("STRING",)
    #RETURN_TYPES = ("*",)
    FUNCTION = "calculate"
    CATEGORY = "SBCODE"

    def calculate(self, number1, number2, operation):
        try:
            if operation == "+":
                result = number1 + number2
            elif operation == "-":
                result = number1 - number2
            elif operation == "*":
                result = number1 * number2
            elif operation == "/":
                if number2 == 0:
                    return ("Error: Division by zero",)
                result = number1 / number2
            elif operation == "%":
                result = number1 % number2
            else:
                return ("Error: Unknown operation",)

            return (f"Result: {result}",)
        except Exception as e:
            return (f"Error: {str(e)}",)


NODE_CLASS_MAPPINGS = {
    "ImageStitcher": ImageStitcher,
    "CalculatorNode": CalculatorNode
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "ImageStitcher": "Image Stitcher",
    "CalculatorNode": "Basic Calculator"
}