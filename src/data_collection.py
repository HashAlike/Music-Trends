import os
import requests
import time
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
from googleapiclient.discovery import build


load_dotenv()

YTB_KEY= os.getenv("YOUTUBE_API_KEY")
YTB_URL= "https://www.googleapis.com/youtube/v3/search"


youtube = build("youtube", "v3", developerKey=YTB_KEY)


def search_videos(term,max_results):
    request = youtube.search().list(
        part = "snippet",
        q = term,
        type = "video",
        maxResults = max_results
    )
    response= request.execute()

    ytb_list= []
    for i in response["items"]:
        data = {
            "video_id" : i["id"]["videoId"],
            "video_title" : i["snippet"]["title"],
            "description" : i["snippet"]["description"],
            "channel" : i["snippet"]["channelTitle"],
            "channel_id" : i["snippet"]["channelId"],
            "published" : i["snippet"]["publishTime"]
        }

        ytb_list.append(data)

    ytb_df= pd.DataFrame(ytb_list)

    return ytb_df


def check_file(path):
    extension = Path(path).suffix.lower()

    if extension == ".csv":
        return "CSV File"
    elif extension == ".json":
        return "JSON File"
    elif extension == ".tsv":
        return "TSV File"
    else:
        raise ValueError("Unknown File Type")



def data_loader(path, delimiter= None):
    file_type= check_file(path)
    if file_type== "CSV File":
        if delimiter is None:
            df = pd.read_csv(path, sep=None, engine="python")
        else: 
            df= pd.read_csv(path, sep=delimiter)
    elif file_type== "JSON File":
        df= pd.read_json(path)
    elif file_type== "TSV File":
        df= pd.read_csv(path, sep="\t")

    return df


def find_files(folder_path):

    files = []

    folder = Path(folder_path)


    for item in folder.iterdir():
        

        if item.name == ".ipynb_checkpoints":
            continue

        if item.is_file():
            extension= item.suffix.lower()
            if extension in [".csv",".tsv",".json"]:
                files.append(item)


        elif item.is_dir():
            files.extend(find_files(item))

    return files


def batch_loader(folder_path):

    data_frames= {}

    all_path= find_files(folder_path)

    for i in all_path:
        df= data_loader(i)

        data_frames[i.stem] = df

    return data_frames


