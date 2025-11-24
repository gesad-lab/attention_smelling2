import pandas as pd
import time
import os
import requests
from functools import lru_cache, wraps

# Some utility keys and functions
COMPLEX_METHOD_KEY = 'complex_method'
MULTI_ABSTRACTION_KEY = 'multi_abstraction'
LONG_LIST_KEY = 'long_list'

# some utility functions
def load_csv_from_google_drive(document_id) -> pd.DataFrame:
  """
  Loads a CSV file from Google Drive into a pandas DataFrame using the document ID.
  Args:
      document_id: The unique ID of the Google Drive document.
  Returns:
      A pandas DataFrame containing the CSV data.
  """

  document_id = str(document_id)
  download_url = 'https://drive.google.com/file/d/1f1uwAEeysZUJS1wgjFsyj07oJ5nMD_fs/view?usp=drive_link'
  print(f"Downloading CSV from Google Drive: {download_url}")
  df = pd.read_csv(download_url)
  return df

def save_dfs_map_as_csv(df_map, output_dir):
  """Saves all DataFrames in a dictionary to CSV files.

  Args:
      df_map: A dictionary where keys are DataFrame names and values are pandas DataFrames.
      output_dir: The directory to save the CSV files to.
  """
  # if output_id doesn't exist, create it
  if not os.path.exists(output_dir):
    os.makedirs(output_dir)

  for df_key, df in df_map.items():
    if not isinstance(df, pd.DataFrame):
      print(f"* Value for key '{df_key}' is not a pandas DataFrame. Ignoring it.")
      continue
    csv_filename = os.path.join(output_dir, f"{df_key}.csv")
    df.to_csv(csv_filename, index=False)
    print(f"DataFrame '{df_key}' saved to '{csv_filename}'.")


def load_dfs_map_from_csv(csv_dir: str, df_map: dict):
  """
  Loads DataFrames from CSV files and updates the code_smells_df_map.

  Args:
      csv_dir: The directory containing the CSV files.
      df_map: A dictionary where keys are DataFrame names and values are pandas DataFrames.
  """
  # if output_id doesn't exist, return without do nothing
  if not os.path.exists(csv_dir):
    print(f"Directory '{csv_dir}' doesn't exist. Nothing to load.")
    return
  for filename in os.listdir(csv_dir):
      if filename.endswith(".csv"):
          code_smell_name = filename[:-4]  # Remove the .csv extension
          csv_path = os.path.join(csv_dir, filename)
          df = pd.read_csv(csv_path)
          df_map[code_smell_name] = df
          print(f"Loaded DataFrame '{code_smell_name}' from '{csv_path}'.")

def load_and_save_on_disk(path: str, data_map: dict):
  """ Decorator to load and save the data on disk. """
  def decorator(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
      load_dfs_map_from_csv(csv_dir=path, df_map=data_map)
      result = func(*args, **kwargs)
      save_dfs_map_as_csv(df_map=data_map, output_dir=path)
      return result
    return wrapper
  return decorator


def estimate_number_of_tokens(_messages):
    """
    Estimates the number of tokens for the given messages.
    Args:
        _messages: The list of messages to estimate tokens for.
    Returns:
        The estimated number of tokens.
    """
    # counting the approximate number of tokens for the messages
    total_chars = 0
    for msg in _messages:
        total_chars += len(msg["content"])
    # estimated tokens per char is 0.25
    estimated_tokens = total_chars * 0.25
    # To avoid limits over time, we consider increasing the max tokens
    considered_max_tokens = int(estimated_tokens * 1.5)
    # print(f"Estimated number of tokens: {considered_max_tokens}")
    return min(considered_max_tokens, 16384)

def retry_until_true(max_retries=5, delay=1):
    """
    A decorator that retries the function until true is returned.

    Args:
    - max_retries (int): Maximum number of retries.
    - delay (int): Delay in seconds between retries.

    Returns:
    - Wrapper function with retry logic.
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            retries = 0
            while retries < max_retries:
                result = func(*args, **kwargs)

                # Check the condition
                if result:
                    print("Condition satisfied. Exiting retry loop.")
                    return result

                print(f"Condition not met. Retrying {retries + 1}/{max_retries}...")
                retries += 1
                time.sleep(delay)

            print("Max retries reached. Exiting.")
            return result

        return wrapper
    return decorator

def run_if_condition(run_func, test_func, *args, **kwargs):
    """
    Runs the `run_func` only if `test_func` returns True.

    Args:
        run_func (function): The function to be run conditionally.
        test_func (function): The function to check the condition.
        *args: Positional arguments to pass to both functions.
        **kwargs: Keyword arguments to pass to both functions.

    Returns:
        The result of `run_func` if `test_func` is True, otherwise None.
    """
    if test_func(*args, **kwargs):
        print(f"Condition satisfied. Running '{run_func.__name__}'.")
        return run_func(*args, **kwargs)
    else:
        print(f"Condition not satisfied. Skipping '{run_func.__name__}'.")
        return None

@lru_cache(maxsize=250)
def call_openai_api(user_msg, context=None, model="gpt-5.1", temperature=None, top_p=None, frequency_penalty=None, presence_penalty=None, response_as_json=True,):
    """
    Calls the OpenAI API with the given prompt.

    Args:
        user_msg: The prompt to send to the API.
        context: The context to send to the API.
        model: The model to use for the API call.
        temperature: The temperature to use for the API call.

    Returns:
        The response from the API.
    """

    api_key = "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"
    
    if not api_key:
        raise ValueError("API key not found. Please set 'OPENAI_TOKEN' in the userdata.")

    api_url = "https://api.openai.com/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    # Define the messages to send to the model
    _messages = []

    if context is not None:
        _messages.append({
            "role": "system",
            "content": context,
        })


    # Adding the user message
    _messages.append(
        {
            "role": "user",
            "content": user_msg,
        }
    )

    data = {
        "model": model,
        "messages": _messages,
        "max_tokens": estimate_number_of_tokens(_messages),
    }

    if temperature is not None:
        data["temperature"] = temperature

    if top_p is not None:
        data["top_p"] = top_p

    if frequency_penalty is not None:
        data["frequency_penalty"] = frequency_penalty

    if presence_penalty is not None:
        data["presence_penalty"] = presence_penalty

    if response_as_json:
        data["response_format"] = {"type": "json_object"}

    response = requests.post(api_url, headers=headers, json=data, timeout=180)
    response.raise_for_status()

    return response.json()

