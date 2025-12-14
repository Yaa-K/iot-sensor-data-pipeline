import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


def simulate_sensor_data(
    start="2025-01-01 00:00",
    periods=24 * 12,           # 24 hours * 12 points per hour = every 5 min
    freq="5min",
    temp_base=25.0,
    hum_base=60.0,
    anomaly_fraction=0.02,     # 2% of points will be anomalies
    random_seed=42
) -> pd.DataFrame:
    """
    Simulate temperature and humidity time series with daily patterns,
    random noise, and a few injected anomalies.
    """
    rng = np.random.default_rng(random_seed)

    # Time index
    time_index = pd.date_range(start=start, periods=periods, freq=freq)

    # Represent time in radians for a smooth daily cycle
    t = np.arange(periods)
    daily_cycle = 2 * np.pi * t / periods  # one full cycle per day

    # Baseline signals with smooth daily pattern
    temp = temp_base + 5 * np.sin(daily_cycle)      # +/- 5°C daily swing
    hum = hum_base - 10 * np.sin(daily_cycle)       # humidity inversely related

    # Add random noise
    temp += rng.normal(0, 0.7, size=periods)        # small noise
    hum += rng.normal(0, 2.0, size=periods)         # slightly larger noise

    # Inject anomalies (sudden spikes/drops)
    num_anomalies = max(1, int(anomaly_fraction * periods))
    anomaly_idx = rng.choice(periods, size=num_anomalies, replace=False)

    temp_anomaly_shift = rng.choice([8, -8, 10, -10], size=num_anomalies)
    hum_anomaly_shift = rng.choice([15, -15, 20, -20], size=num_anomalies)

    temp[anomaly_idx] += temp_anomaly_shift
    hum[anomaly_idx] += hum_anomaly_shift

    df = pd.DataFrame(
        {
            "timestamp": time_index,
            "temperature_C": temp,
            "humidity_pct": hum,
        }
    ).set_index("timestamp")

    # Mark which points we injected as "true" anomalies (for validation)
    df["is_injected_anomaly"] = False
    df.loc[df.index[anomaly_idx], "is_injected_anomaly"] = True

    return df


def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Basic preprocessing: ensure datetime index, sort, and handle missing values.
    """
    df = df.copy()

    # Just in case, sort by timestamp and forward-fill any missing values
    df = df.sort_index()
    df = df.ffill().bfill()

    return df


def detect_anomalies_rolling_zscore(
    df: pd.DataFrame,
    column: str,
    window: int = 24,     # number of points in rolling window
    z_thresh: float = 3.0
) -> pd.Series:
    """
    Simple anomaly detection using rolling z-score.
    Flags points where |z| > z_thresh as anomalies.
    """
    series = df[column]

    rolling_mean = series.rolling(window=window, min_periods=window//2).mean()
    rolling_std = series.rolling(window=window, min_periods=window//2).std()

    z_scores = (series - rolling_mean) / rolling_std

    # Avoid issues where std is 0 (division by zero → NaN)
    anomalies = z_scores.abs() > z_thresh
    anomalies = anomalies.fillna(False)

    return anomalies


def run_pipeline():
    # Set up folders
    base_dir = Path(__file__).resolve().parent.parent  # go up from src/
    data_dir = base_dir / "data"
    plots_dir = base_dir / "plots"
    data_dir.mkdir(exist_ok=True)
    plots_dir.mkdir(exist_ok=True)

    # 1. Simulate data
    df_raw = simulate_sensor_data(
        start="2025-01-01 00:00",
        periods=24 * 12 * 3,   # 3 days of data
        freq="5min"
    )

    # Save simulated data
    csv_path = data_dir / "sensor_data.csv"
    df_raw.to_csv(csv_path)
    print(f"Simulated data saved to {csv_path}")

    # 2. Preprocess
    df = preprocess_data(df_raw)

    # 3. Detect anomalies for both temperature and humidity
    df["temp_anomaly"] = detect_anomalies_rolling_zscore(
        df, column="temperature_C", window=36, z_thresh=3.0
    )
    df["hum_anomaly"] = detect_anomalies_rolling_zscore(
        df, column="humidity_pct", window=36, z_thresh=3.0
    )

    print(
        f"Detected {df['temp_anomaly'].sum()} temperature anomalies "
        f"and {df['hum_anomaly'].sum()} humidity anomalies."
    )

    # 4. Plot results
    fig, axes = plt.subplots(2, 1, figsize=(12, 8), sharex=True)

    # Temperature
    axes[0].plot(df.index, df["temperature_C"], label="Temperature (°C)")
    axes[0].scatter(
        df.index[df["temp_anomaly"]],
        df.loc[df["temp_anomaly"], "temperature_C"],
        marker="o",
        label="Anomalies",
    )
    axes[0].set_ylabel("Temperature (°C)")
    axes[0].legend()
    axes[0].grid(True)

    # Humidity
    axes[1].plot(df.index, df["humidity_pct"], label="Humidity (%)")
    axes[1].scatter(
        df.index[df["hum_anomaly"]],
        df.loc[df["hum_anomaly"], "humidity_pct"],
        marker="o",
        label="Anomalies",
    )
    axes[1].set_ylabel("Humidity (%)")
    axes[1].set_xlabel("Time")
    axes[1].legend()
    axes[1].grid(True)

    fig.suptitle("Simulated IoT Sensor Data with Anomaly Detection", fontsize=14)
    fig.tight_layout()

    plot_path = plots_dir / "anomalies.png"
    plt.savefig(plot_path, dpi=150)
    print(f"Plot saved to {plot_path}")
    plt.close(fig)


if __name__ == "__main__":
    run_pipeline()
