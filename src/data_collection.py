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


def classify_files(paths, root_path):

    result = {}

    for path in paths:

        relative_path = path.relative_to(root_path)
        current = result

        for folder in relative_path.parts[:-1]:
            current = current.setdefault(folder, {})

        current[relative_path.name] = path

    return result





def batch_loader(classify_paths, wanted_folder_path, root_path):

    data_frames = {}

    for key, value in classify_paths[wanted_folder_path].items():

        if isinstance(value, Path):
            df = data_loader(value)

            relative_path = value.relative_to(root_path)
            data_frames[str(relative_path)] = df

        elif isinstance(value, dict):
            data_frames.update(
                batch_loader(
                    {key: value},
                    key,
                    root_path
                )
            )

    return data_frames



