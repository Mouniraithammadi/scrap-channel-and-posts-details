
import urllib.parse
import json
import re
from bs4 import BeautifulSoup
import traceback
import requests
import re
import json 
token = "28afaa4f19894696b39d97055a32fee2dcd68d954eb"






url = "https://www.youtube.com/@TobiasKabel/videos"
def get_youtube_channel_text_using_requests(channel_url: str) -> str | None:
    

    # Scrape.do API endpoint -- use the input channel_url (not the hardcoded url variable)
    api_url = f"https://api.scrape.do/?token={token}&url={channel_url}"

    # Custom headers to mimic a real browser request
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36",
        "Upgrade-Insecure-Requests": "1",
        "sec-ch-ua": '"Brave";v="141", "Not?A_Brand";v="8", "Chromium";v="141"',
        "sec-ch-ua-arch": '"x86"',
        "sec-ch-ua-bitness": '"64"',
        "sec-ch-ua-full-version-list": '"Brave";v="141.0.0.0", "Not?A_Brand";v="8.0.0.0", "Chromium";v="141.0.0.0"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-model": '""',
        "sec-ch-ua-platform": '"Windows"',
        "sec-ch-ua-platform-version": '"19.0.0"',
        "sec-ch-ua-wow64": "?0"
    }

    # Send the request
    response = requests.get(api_url, headers=headers)

    # Check the response status
    if response.status_code == 200:
        return response.text
    else:
        return None
    



def parse_youtube_html(html):
    """
    Parses a YouTube channel's HTML file to extract channel and video details.

    The script finds the 'ytInitialData' JSON object embedded in the HTML,
    extracts it, and then parses it to retrieve the required information.

    Args:
        input_filename (str): The name of the input HTML file.
        output_filename (str): The name of the output JSON file to save the data.
    """
    try:
        

        # Use BeautifulSoup to parse the HTML and find the correct script tag
        soup = BeautifulSoup(html, 'html.parser')
        data_script = None
        for script in soup.find_all('script'):
            if 'ytInitialData' in script.text:
                data_script = script.text
                break
        
        if not data_script:
            print("Error: Could not find the 'ytInitialData' script tag in the HTML file.")
            return

        # Use regex to isolate the JSON object from the script tag
        json_match = re.search(r"var ytInitialData = ({.*?});", data_script)
        if not json_match:
            print("Error: Could not extract the JSON object from the script tag.")
            return

        data = json.loads(json_match.group(1))

        # --- Channel Details Extraction ---
        channel_metadata = data.get("metadata", {}).get("channelMetadataRenderer", {})
        
        # Corrected path for subscribers and video count
        subscribers = "N/A"
        video_count = "N/A"
        try:
            # Navigate through the deeply nested structure in the header
            metadata_rows = data.get("header", {})\
                .get("pageHeaderRenderer", {})\
                .get("content", {})\
                .get("pageHeaderViewModel", {})\
                .get("metadata", {})\
                .get("contentMetadataViewModel", {})\
                .get("metadataRows", [])
            
            # The second row contains subscriber and video info
            if len(metadata_rows) > 1:
                metadata_parts = metadata_rows[1].get("metadataParts", [])
                if len(metadata_parts) > 0:
                    subscribers = metadata_parts[0].get("text", {}).get("content", "N/A")
                if len(metadata_parts) > 1:
                    video_count = metadata_parts[1].get("text", {}).get("content", "N/A")
        except (IndexError, KeyError, TypeError):
            # Gracefully handle cases where this part of the JSON is structured differently
            print("Could not extract subscriber and video count from header.")

        channel_details = {
            "name": channel_metadata.get("title", "N/A"),
            "url": channel_metadata.get("channelUrl", "N/A"),
            "subscribers": subscribers,
            "video_count": video_count
        }

        # --- Video Details Extraction ---
        # Navigate to the list of video renderers in the "Videos" tab
        videos_list = data.get("contents", {})\
                          .get("twoColumnBrowseResultsRenderer", {})\
                          .get("tabs", [{}])[1]\
                          .get("tabRenderer", {})\
                          .get("content", {})\
                          .get("richGridRenderer", {})\
                          .get("contents", [])
        
        extracted_videos = []
        for item in videos_list:
            # Check for both video and continuation items
            video_renderer = item.get("richItemRenderer", {}).get("content", {}).get("videoRenderer")
            if video_renderer:
                video_id = video_renderer.get("videoId")
                video_details = {
                    "title": video_renderer.get("title", {}).get("runs", [{}])[0].get("text", "N/A"),
                    "url": f"https://www.youtube.com/watch?v={video_id}" if video_id else "N/A",
                    "views": video_renderer.get("viewCountText", {}).get("simpleText", "N/A"),
                    "publish_date": video_renderer.get("publishedTimeText", {}).get("simpleText", "N/A"),
                    "thumbnail": video_renderer.get("thumbnail", {}).get("thumbnails", [{}])[-1].get("url", "N/A")
                }
                extracted_videos.append(video_details)

        # --- Combine and Save Data ---
        return  {
            "channel_details": channel_details,
            "video_details": extracted_videos
        }


    
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as e:
        
        traceback.print_exc()
        print(f"An error occurred while parsing the data: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")







def get_channel_feeds(url: str):
    
    html = get_youtube_channel_text_using_requests(url)
    if html is None:
        return None
    return  parse_youtube_html(html)

if __name__ == "__main__":
    data = get_channel_feeds(url)
    print(data)



