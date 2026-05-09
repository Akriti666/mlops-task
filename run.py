import argparse
import json
import logging
import os
import sys
import time

import numpy as np
import pandas as pd
import yaml


def setup_logger(log_file):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
    )


def write_error_metrics(output_file, version, message):
    error_data = {
        "version": version,
        "status": "error",
        "error_message": message,
    }

    with open(output_file, "w") as f:
        json.dump(error_data, f, indent=2)

    print(json.dumps(error_data, indent=2))


def validate_config(config):
    required_fields = ["seed", "window", "version"]

    for field in required_fields:
        if field not in config:
            raise ValueError(f"Missing config field: {field}")

    if not isinstance(config["window"], int) or config["window"] <= 0:
        raise ValueError("window must be a positive integer")


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)

    args = parser.parse_args()

    setup_logger(args.log_file)

    start_time = time.time()

    logging.info("Job started")

    version = "unknown"

    try:
        # Validate config file exists
        if not os.path.exists(args.config):
            raise FileNotFoundError("Config file not found")

        # Load config
        with open(args.config, "r") as f:
            config = yaml.safe_load(f)

        if config is None:
            raise ValueError("Config file is empty")

        validate_config(config)

        seed = config["seed"]
        window = config["window"]
        version = config["version"]

        np.random.seed(seed)

        logging.info(
            f"Config validated | seed={seed}, window={window}, version={version}"
        )

        # Validate input file
        if not os.path.exists(args.input):
            raise FileNotFoundError("Input CSV file not found")

        # Read CSV
        df = pd.read_csv(args.input)

        if df.empty:
            raise ValueError("Input CSV is empty")

        if "close" not in df.columns:
            raise ValueError("Missing required column: close")

        logging.info(f"Rows loaded: {len(df)}")

        # Rolling mean
        logging.info("Computing rolling mean")

        df["rolling_mean"] = df["close"].rolling(window=window).mean()

        # Signal generation
        logging.info("Generating signals")

        df["signal"] = np.where(
            df["close"] > df["rolling_mean"],
            1,
            0
        )

        signal_rate = round(df["signal"].mean(), 4)

        latency_ms = int((time.time() - start_time) * 1000)

        metrics = {
            "version": version,
            "rows_processed": int(len(df)),
            "metric": "signal_rate",
            "value": signal_rate,
            "latency_ms": latency_ms,
            "seed": seed,
            "status": "success",
        }

        with open(args.output, "w") as f:
            json.dump(metrics, f, indent=2)

        logging.info(f"Metrics summary: {metrics}")
        logging.info("Job completed successfully")

        print(json.dumps(metrics, indent=2))

    except Exception as e:
        logging.exception("Job failed")

        write_error_metrics(
            args.output,
            version,
            str(e)
        )

        sys.exit(1)


if __name__ == "__main__":
    main()