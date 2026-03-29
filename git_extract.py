import pandas as pd
import requests
from functions import get_hex_content,should_skip
import os

class GitExtractor:
    def __init__(self):
        self.BASE_URL = "https://api.github.com"
        GITHUB_TOKEN = ""
        self.HEADERS = {"Authorization": f"Bearer {GITHUB_TOKEN}"}
        self.params = {"per_page": 100,"visibility": "all", "affiliation": "owner"}
        self.filename = 'content_metadatas.csv'

    def get_repos(self):
        url = f"{self.BASE_URL}/user/repos"
        response = requests.get(url, headers=self.HEADERS, params=self.params)
        return response.json()

    def extract_files(self): 
        repos = self.get_repos()
        for repo in repos:
            self.extract_file_blob(repo['url']) 

    def extract_file_blob(self,repo_url):
        repo_response = requests.get(repo_url, headers=self.HEADERS, params=self.params)
        repo_name = repo_url.split('/')[-1]
        #get the branch of the url
        repo_branch = repo_response.json()['default_branch']
        date_created = repo_response.json()['created_at']
        date_modified =repo_response.json()['pushed_at']
        latest_commit_url = f'{repo_url}/git/ref/heads/{repo_branch}'
    
        if os.path.exists(self.filename):
            df = pd.read_csv(self.filename)
            repos = df['repo'].unique()
            if repo_name in repos:
                last_date = pd.to_datetime(df[df['repo']==repo_name]['date_modified'].unique().max())
                if pd.to_datetime(date_modified)>last_date:
                    repo_commit_url = f"{repo_url}/commits"
                    r = requests.get(repo_commit_url, headers=self.HEADERS, params={"per_page": 100})
                    commits = r.json()
                    df['temp_id'] = df['repo']+'-'+df['filename']
                    unused_sha=[{'sha':commit['sha'],'date':commit['commit']['committer']['date']} for index,commit in enumerate(commits) if last_date < pd.to_datetime(commit['commit']['committer']['date'])]
                    unused_sha.reverse()
                    add_df = pd.DataFrame(columns=['temp_id','date_created','date_modified','repo','filename','content','semantic','summary'])
                    for unused in unused_sha:
                        file_tree_url = f'{repo_url}/git/trees/{unused['sha']}?recursive=1'
                        file_tree_response = requests.get(file_tree_url, headers=self.HEADERS, params={"per_page": 100})
                        files_content = [{'date_created':date_created,'date_modified':date_modified,'repo':repo_name,'filename':file.get('path'),
                                      'content':get_hex_content(f'{repo_url}/git/blobs/{file['sha']}',HEADERS=self.HEADERS,params=self.params),'semantic':False,'summary':None} for file in file_tree_response.json()['tree']  if file["type"] == "blob" and not should_skip(file["path"], file.get("size"))]
                        updating_df = pd.DataFrame(files_content)
                        updating_df['temp_id'] = updating_df['repo']+'-'+updating_df['filename']
                        add_df = add_df.set_index("temp_id").combine_first(updating_df.set_index("temp_id")).reset_index()
                    df = add_df.set_index("temp_id").combine_first(df.set_index("temp_id")).reset_index()
                    df.drop('temp_id',axis=1,inplace=True)
                else:
                    print('skipping')
                    return
                #check if the date updated on the df for the repo is 
                # i want to replace existing rows and add new rows into the dataframe
                # how do i get the new df containing the new changes
                # i'm thinking iterate through the commit and get the one whose updared date that is equal or less than the updated date of 
                # updated date in the csv file for that repo
            else:
                #get all
                latest_commit_response = requests.get(latest_commit_url, headers=self.HEADERS, params=self.params)
                if latest_commit_response.status_code==409:
                    return
            
                latest_commit_sha=latest_commit_response.json()['object']['sha']
                file_tree_url = f'{repo_url}/git/trees/{latest_commit_sha}?recursive=1'
                file_tree_response = requests.get(file_tree_url, headers=self.HEADERS, params=self.params)
                if file_tree_response.status_code != 200:
                    print(file_tree_response.json())
                #filter the file type and get content
                files_content = [{'date_created':date_created,'date_modified':date_modified,'repo':repo_name,'filename':file.get('path'),
                                  'content':get_hex_content(f'{repo_url}/git/blobs/{file['sha']}',HEADERS=self.HEADERS,params=self.params),'semantic':False,'summary':None} for file in file_tree_response.json()['tree']  if file["type"] == "blob" and not should_skip(file["path"], file.get("size"))]
                repo_df = pd.DataFrame(files_content)
                # merge this repo_df to the existing df
                df = pd.concat([df,repo_df])
            #get the latest djustment and merge
        else:
            #get all
            latest_commit_response = requests.get(latest_commit_url, headers=self.HEADERS, params=self.params)
            if latest_commit_response.status_code==409:
                return
        
            latest_commit_sha=latest_commit_response.json()['object']['sha']
            file_tree_url = f'{repo_url}/git/trees/{latest_commit_sha}?recursive=1'
            file_tree_response = requests.get(file_tree_url, headers=self.HEADERS, params=self.params)
            if file_tree_response.status_code != 200:
                print(file_tree_response.json())
            #filter the file type and get content
            files_content = [{'date_created':date_created,'date_modified':date_modified,'repo':repo_name,'filename':file.get('path'),
                              'content':get_hex_content(f'{repo_url}/git/blobs/{file['sha']}',HEADERS=self.HEADERS,params=self.params),'semantic':False,'summary':None} for file in file_tree_response.json()['tree']  if file["type"] == "blob" and not should_skip(file["path"], file.get("size"))]
            df = pd.DataFrame(files_content)
            
        df.dropna(subset='content',inplace=True)
        df = df[~df['filename'].str.startswith('.')].copy()
        df.reset_index(inplace=True,drop=True)
        return df.to_csv(self.filename,index=False)