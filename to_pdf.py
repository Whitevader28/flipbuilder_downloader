import os
import re
import argparse
from PIL import Image

# Removed natural_sort_key function as standard lexicographical sort works
# correctly for zero-padded file names (e.g., '001', '010', '100').

def convert_jpgs_to_pdf(input_dir, output_pdf):
    """
    Finds and converts all JPG/JPEG files in a directory into a single PDF,
    assuming the files are numerically named with zero-padding (e.g., 001.jpg, 002.jpg).
    The files are sorted lexicographically by filename.
    """
    print(f"Searching for JPEG files in: {input_dir}")

    # 1. Find all relevant files
    image_paths = []
    for filename in os.listdir(input_dir):
        # Only consider files that look like 'number.jpg' or 'number.jpeg'
        if re.match(r'^\d+\.(jpg|jpeg)$', filename, re.IGNORECASE):
            full_path = os.path.join(input_dir, filename)
            image_paths.append(full_path)

    if not image_paths:
        print("Error: No files matching the 'number.jpg' pattern found in the directory.")
        return

    # 2. Sort the paths
    # For zero-padded names (like '001', '010', '100'), standard string sort is correct.
    image_paths.sort()

    print(f"Found {len(image_paths)} images. Processing order:")
    for i, path in enumerate(image_paths):
        print(f"  {i+1}. {os.path.basename(path)}")

    # 3. Open images and convert/save to PDF
    try:
        # Open the first image, which will act as the container for the PDF
        img_list = []
        
        # Read the first image outside the loop to be the PDF starter
        first_image = Image.open(image_paths[0]).convert('RGB')

        # Read the rest of the images
        if len(image_paths) > 1:
            for path in image_paths[1:]:
                img = Image.open(path).convert('RGB')
                img_list.append(img)
        
        # Save the first image, appending all others
        first_image.save(
            output_pdf, 
            save_all=True, 
            append_images=img_list, 
            compression='jpeg',
            quality=90
        )
        
        print(f"\nSuccess! PDF saved to: {output_pdf}")

    except FileNotFoundError as e:
        print(f"Error: File not found during processing: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

def main():
    """Main function to handle command-line arguments."""
    # Ensure the required Pillow library is installed: pip install Pillow
    parser = argparse.ArgumentParser(
        description="Converts numerically named, zero-padded JPG files in a directory to a single PDF."
    )
    parser.add_argument(
        '--input_dir', 
        type=str, 
        required=True, 
        help='The directory containing the JPG files (e.g., ./my_images)'
    )
    parser.add_argument(
        '--output_pdf', 
        type=str, 
        default='output.pdf', 
        help='The name of the output PDF file (e.g., final_document.pdf)'
    )
    
    args = parser.parse_args()
    
    # Check if the input directory exists
    if not os.path.isdir(args.input_dir):
        print(f"Error: Input directory not found at '{args.input_dir}'")
        return

    convert_jpgs_to_pdf(args.input_dir, args.output_pdf)

if __name__ == "__main__":
    main()
