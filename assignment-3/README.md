# Assignment 3 - AI in Software Engineering Practice

## Project description

This project uses a Large Language Model (LLM) to classify software reports into three categories:

- Bug
- Question
- Feature request

The application reads text reports from the `reports` folder, sends each report to a local Ollama model for classification, and saves the results in a CSV file.

## Requirements

- Python 3
- Ollama
- The `llama3.2:latest` model

No additional Python packages are required.

## How to run

1. Make sure Ollama is running.
2. Make sure the model is available:

   ```powershell
   ollama pull llama3.2:latest
   ```

3. Open a terminal in the `assignment-3` folder.
4. Run the application:

   ```powershell
   py main.py
   ```

## Output

The classification results are saved to:

`reports/summary.csv`

The CSV file contains the report filename and its predicted category.