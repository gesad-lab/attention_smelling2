import pandas as pd
import time
import os
import requests
import re
import json
from functools import lru_cache, wraps
from typing import Any, Dict, List, Optional, Union


# Some utility keys and functions
COMPLEX_METHOD_KEY = 'complex_method'
MULTI_ABSTRACTION_KEY = 'multi_abstraction'
LONG_LIST_KEY = 'long_list'

# some utility functions
def load_csv_from_google_drive(csv_path) -> pd.DataFrame:
  """
  Loads a CSV file from Google Drive into a pandas DataFrame using the csv_path.
  It automatically converts 'view' links to 'direct download' links.
  
  Args:
      csv_path: The link of a Google Drive document or local path.
  Returns:
      A pandas DataFrame containing the CSV data.
  """
  
  # Verifica se é uma URL do Google Drive
  if "drive.google.com" in csv_path:
      # Tenta extrair o ID do arquivo usando Expressão Regular (Regex)
      # Procura por padrões como /d/ID_DO_ARQUIVO/
      file_id_match = re.search(r'/d/([a-zA-Z0-9_-]+)', csv_path)
      
      if file_id_match:
          file_id = file_id_match.group(1)
          # Constrói a URL de download direto
          download_url = f'https://drive.google.com/uc?id={file_id}&export=download'
          print(f"Downloading CSV from Google Drive (Direct URL): {download_url}")
          return pd.read_csv(download_url)
      else:
          print("Aviso: URL do Google Drive detectada, mas não foi possível extrair o ID. Tentando ler diretamente.")
  
  # Se não for Google Drive ou falhar a extração, tenta ler normal (pode ser arquivo local)
  print(f"Loading CSV from: {csv_path}")
  return pd.read_csv(csv_path)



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
def call_openai_api(
    user_msg: str,
    context: Optional[str] = None,
    model: str = "gpt-5-mini",
    temperature: Optional[float] = None,
    top_p: Optional[float] = None,
    frequency_penalty: Optional[float] = None,
    presence_penalty: Optional[float] = None,
    response_as_json: bool = True,
    timeout: int = 500,
    max_output_tokens: Optional[int] = None,
    max_output_tokens_cap: int = 8192,
) -> Union[Dict[str, Any], requests.Response]:
    """
    Call the OpenAI Responses API using the newest pattern.

    Args:
        user_msg:
            The user prompt to send to the model.
        context:
            Optional high-level instructions / system context.
        model:
            Model name (e.g., "gpt-5-mini").
        temperature:
            Sampling temperature.
        top_p:
            Nucleus sampling parameter.
        frequency_penalty:
            Frequency penalty for repeated tokens.
        presence_penalty:
            Presence penalty to encourage new topics.
        response_as_json:
            If True, return response.json(); otherwise return the
            raw `requests.Response`.
        timeout:
            HTTP request timeout in seconds.
        max_output_tokens:
            Desired max_output_tokens. If None, it is estimated from
            the input messages and capped by `max_output_tokens_cap`.
        max_output_tokens_cap:
            Upper safety cap for max_output_tokens.

    Returns:
        Parsed JSON dict (default) or the raw `requests.Response`.

    Raises:
        ValueError:
            If the API key is missing.
        requests.exceptions.HTTPError:
            If the HTTP request fails (via `raise_for_status()`).
    """

    if os.environ.get("MOCK_OPENAI", "false").lower() == "true":
        return {
            "choices": [
                {
                    "message": {
                        # coloque um label válido do seu experimento
                        "content": "NO_SMELL"
                    }
                }
            ],
            "model": model,
            "usage": {
                "input_tokens": 10,
                "output_tokens": 5
            }
    }

    responses_url = "https://api.openai.com/v1/responses"

    def _get_openai_api_key() -> str:
        """Return the OpenAI API key from AS_OPENAI_API_TOKEN."""
        api_key = os.environ.get("AS_OPENAI_API_TOKEN", "")

        if not api_key:
            raise ValueError(
                "API key not found. Please set the 'AS_OPENAI_API_TOKEN' "
                "environment variable."
            )
        return api_key


    def _build_headers(api_key: str) -> Dict[str, str]:
        """Build HTTP headers for OpenAI requests."""
        headers: Dict[str, str] = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        headers.setdefault("User-Agent", "attention-smelling/1.0")
        return headers


    def _build_input_messages(
        user_msg: str,
        context: Optional[str] = None,
    ) -> List[Dict[str, str]]:
        """
        Build the `input` messages list for the Responses API.

        Uses a system message for context (if provided) and a user message
        for the actual prompt.
        """
        messages: List[Dict[str, str]] = []
        if context is not None:
            messages.append({"role": "system", "content": context})
        messages.append({"role": "user", "content": user_msg})
        return messages


    def _compute_max_output_tokens(
        messages: List[Dict[str, str]],
        max_output_tokens: Optional[int],
        max_cap: int,
    ) -> int:
        """
        Compute max_output_tokens with a safety cap.

        If max_output_tokens is provided, it is capped by max_cap.
        Otherwise, estimate from the input messages and cap by max_cap.

        Assumes an `estimate_number_of_tokens(messages)` helper exists in
        the same module or import path.
        """
        if max_output_tokens is not None:
            return min(max_output_tokens, max_cap)

        estimated = estimate_number_of_tokens(messages)  # type: ignore[name-defined]
        return min(estimated, max_cap)


    api_key = _get_openai_api_key()
    headers = _build_headers(api_key)

    input_messages = _build_input_messages(user_msg=user_msg, context=context)
    effective_max_output_tokens = _compute_max_output_tokens(
        messages=input_messages,
        max_output_tokens=max_output_tokens,
        max_cap=max_output_tokens_cap,
    )

    payload: Dict[str, Any] = {
        "model": model,
        "input": input_messages,
        "max_output_tokens": effective_max_output_tokens,
        # Reduce token usage for reasoning models
        "reasoning": {"effort": "low"},
    }
    
    # Enforce JSON output format with schema when response_as_json is True
    if response_as_json:
        # Define strict JSON schema for classification response
        classification_schema = {
            "type": "object",
            "properties": {
                "classification": {
                    "type": "string",
                    "enum": ["True", "False"],
                    "description": "Whether the code smell is present"
                }
            },
            "required": ["classification"],
            "additionalProperties": False
        }
        # Use text.format for Responses API with correct structure
        payload["text"] = {
            "verbosity": "low",
            "format": {
                "type": "json_schema",
                "name": "code_smell_classification",
                "strict": True,
                "schema": classification_schema
            }
        }
    else:
        payload["text"] = {"verbosity": "low"}

    # Note: Responses API (gpt-5-mini) doesn't support traditional sampling parameters
    # like temperature, top_p, frequency_penalty, presence_penalty
    # These parameters are silently ignored for compatibility
    # optional_params = {
    #     "temperature": temperature,
    #     "top_p": top_p,
    #     "frequency_penalty": frequency_penalty,
    #     "presence_penalty": presence_penalty,
    # }
    # payload.update({k: v for k, v in optional_params.items() if v is not None})

    response = requests.post(
        responses_url,
        headers=headers,
        json=payload,
        timeout=timeout,
    )
    
    # Capture error details before raising
    if not response.ok:
        print(f"\n[ERRO] API retornou erro {response.status_code}")
        print(f"URL: {responses_url}")
        print(f"Payload enviado: {json.dumps(payload, indent=2)}")
        try:
            error_details = response.json()
            print(f"Detalhes do erro: {json.dumps(error_details, indent=2)}")
        except:
            print(f"Resposta: {response.text}")
    
    response.raise_for_status()

    return response.json() if response_as_json else response

