import argparse
import requests
import pathlib
from typing import List

# Configuration
DOWNLOAD_DIR = "downloads"
# Hardcoded URL template as requested by the user
BASE_URL_TEMPLATE = "https://online.flipbuilder.com/sdtta/dvre/files/mobile/{}.jpg"

# Headers to mimic a browser request, as provided by the user
REQUEST_HEADERS = {
    "Host": "online.flipbuilder.com",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:145.0) Gecko/20100101 Firefox/145.0",
    "Accept": "image/avif,image/jxl,image/webp,image/png,image/svg+xml,image/*;q=0.8,*/*;q=0.5",
    "Accept-Language": "en-US,en;q=0.5",
    "Accept-Encoding": "gzip, deflate, br, zstd",
    "Sec-GPC": "1",
    "Connection": "keep-alive",
    "Referer": "https://online.flipbuilder.com/sdtta/dvre/mobile/index.html",
    # Note: The 'Cookie' header has been simplified slightly for clarity in Python string format.
    # The full cookie string provided in the request headers is included below:
    "Cookie": "first_visit_channel_source={\"channel\":\"\",\"referer\":\"https://www.google.com/\",\"page\":\"https://help.flipbuilder.com/docs/is-there-any-option-for-viewers-to-download-the-online-flipbooks/\",\"time\":1764247822756,\"uuid\":\"BHgeceHICChfG\"}",
    "Sec-Fetch-Dest": "image",
    "Sec-Fetch-Mode": "no-cors",
    "Sec-Fetch-Site": "same-origin",
    "Priority": "u=5, i",
    "TE": "trailers"
}

def main():
    """
    Main function to parse arguments and orchestrate the downloads 
    using a simple for loop, with a hardcoded URL template and specific headers.
    """
    parser = argparse.ArgumentParser(
        description="Download a sequence of files from a hardcoded URL template using specific request headers."
    )
    # The 'template' argument is removed as it's now hardcoded
    
    parser.add_argument(
        "start", 
        type=int, 
        help="The starting number for the sequence (inclusive)."
    )
    parser.add_argument(
        "end", 
        type=int, 
        help="The ending number for the sequence (inclusive)."
    )

    args = parser.parse_args()

    # Create the download directory if it doesn't exist
    download_path = pathlib.Path(DOWNLOAD_DIR)
    download_path.mkdir(exist_ok=True)
    
    print(f"--- Starting Download Sequence ---")
    print(f"Template: {BASE_URL_TEMPLATE}") # Use the hardcoded template for display
    print(f"Range: {args.start} to {args.end}")
    print(f"Saving to: ./{DOWNLOAD_DIR}/\n")

    successful_downloads = 0
    skipped_or_failed = 0

    padding_zeros = len(str(args.end))

    # The simple for loop logic:
    for i in range(args.start, args.end + 1):
        # 1. Format the URL with the current counter 'i' using the hardcoded template
        url = BASE_URL_TEMPLATE.format(i)
        
        # 2. Determine the local filename (e.g., 5.jpg). 
        # Since the template is known to end in .jpg, we can simplify this.

        #Padd with 0s so the files files remain alphabetically sorted

        digits = len(str(i))
        nr = padding_zeros - digits

        filename = "0" * nr + f"{i}.jpg"
        filepath = download_path / filename

        print(f"Processing number {i}: {url}")
        
        try:
            # 3. Send GET request with the specific headers
            r = requests.get(url, headers=REQUEST_HEADERS, timeout=15)
            r.raise_for_status() # Raise exception for 4xx or 5xx status codes
            
            # 4. Save the file content
            with open(filepath, 'wb') as f:
                f.write(r.content)
            
            print(f"  [SUCCESS] Downloaded page {filename}")
            successful_downloads += 1
            
        except requests.exceptions.HTTPError as e:
            # Handle HTTP errors (like 404 Not Found)
            status_code = getattr(e.response, 'status_code', 'Unknown')
            if status_code == 404:
                print(f"  [FAILED] Error 404: Not Found. Skipping.")
            else:
                print(f"  [ERROR] HTTP Error {status_code}: {e}. Skipping.")
            skipped_or_failed += 1
        
        except requests.exceptions.RequestException as e:
            # Handle connection/timeout errors
            print(f"  [ERROR] Request failed: {e}. Skipping.")
            skipped_or_failed += 1


    print("\n--- Download Summary ---")
    print(f"Total range checked: {args.end - args.start + 1}")
    print(f"Successful downloads: {successful_downloads}")
    print(f"Failed or Not Found: {skipped_or_failed}")
    print("------------------------")

if __name__ == "__main__":
    main()
