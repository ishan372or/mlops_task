import argparse
import pandas as pd
import json
import yaml
import os
import logging
import sys
import time
import numpy as np

REQUIRED_COLUMNS_CONFIG=["seed","version","window"]
REQUIRED_COLUMNS_DATA=["timestamp","open","high","low","close","volume_btc","volume_usd"]

def setup_logger(log_file: str):
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout),
        ],
    )

def write_error(output_path:str, version:str, error_message: str):
    error={
        "version": version,
        "status": "error",
        "error_message": error_message
    }
    
    with open(output_path, "w") as f:
        json.dump(error, f,indent=1)
    
def load_config(config_path:str):
    if os.path.exists(config_path) is False:
        raise FileNotFoundError(f"Config file not found at {config_path}")

    with open(config_path, "r") as f:
        config=yaml.safe_load(f)

    if not isinstance(config, dict):
        raise ValueError("Config file must be a dictionary")
    
    for column in config.keys():
        if column not in REQUIRED_COLUMNS_CONFIG:
            raise ValueError(f"Missing required column: {column}")
        
    return config 

def load_data(input_path:str):
    if os.path.exists(input_path) is False:
        raise ValueError(f"Input file not found at {input_path}")
    
    try: 
        df=pd.read_csv(input_path)
    except Exception as e:
        raise ValueError(f"Error loading input file: {e}")
    
    for column in REQUIRED_COLUMNS_DATA:
        if column not in df.columns:
            raise ValueError(f"Missing required column: {column}")
    
    return df

def main():
    parser=argparse.ArgumentParser()

    parser.add_argument("--input")
    parser.add_argument("--config")
    parser.add_argument("--output")
    parser.add_argument("--log-file")

    args=parser.parse_args()
    
    setup_logger(args.log_file)
    
    starttime=time.time()
    version=None
    
    logging.info("Job started")
    
    try:
        config=load_config(args.config)
        
        seed=config["seed"]
        version=config["version"]
        window=config["window"]
        
        np.random.seed(seed)
        
        logging.info(f"Config loaded successfully | seed={seed}, window={window}, version={version}")
        
        df=load_data(args.input)
        logging.info(f"Data loaded successfully | rows={len(df)}")
        
        #rolling mean
        logging.info("Rolling mean calculation started")
        df["rolling_mean"]=df["close"].rolling(window=window).mean()
        
        #Drop rows with NaN values in rolling_mean column
        df=df.dropna(subset=["rolling_mean"])
        
        #signal generation
        logging.info("Signal generation started")
        df["signal"]=(df["close"] > df["rolling_mean"]).astype(int)
        
        signal_rate=float(df["signal"].mean())
        latency_ms=int((time.time() - starttime) * 1000)
        
        metrics={
            "version": version,
            "rows_processed": int(len(df)),
            "metric": "signal_rate",
            "value": round(signal_rate, 4),
            "latency_ms": latency_ms,
            "seed": seed,
            "status": "success",
        }
        
        with open(args.output, "w") as f:
            json.dump(metrics, f, indent=2)

        logging.info(f"Metrics summary: {metrics}")
        logging.info("Job completed successfully")
        
        sys.exit(0)
    except Exception as e:
        error= str(e)
        logging.exception("Job failed")        
        write_error(args.output, version if version else "unknown", error)
        sys.exit(1)
        
if __name__ == "__main__":
    main()
        
        
        
    
    
    