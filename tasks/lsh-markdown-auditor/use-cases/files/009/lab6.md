# Lab 6: Reading sensor data

In this lab you will load a day of readings from the greenhouse sensors, clean them up and find the hottest hour.
Work through the steps in order; each one builds on the last.

## Setup

1. Open a new file called `lab6.py` and import the helpers:

   ```python
   import csv
   from statistics import mean
   ```

2. Write a function that loads the readings. Each row of `readings.csv` has a timestamp and a temperature:

   ```python
   def load(path):
       with open(path, newline="") as f:
           return [
               (row["time"], float(row["temp_c"]))
               for row in csv.DictReader(f)
               if row["temp_c"]
  ]
   ```

   Rows with an empty temperature are skipped, which happens when a sensor drops out.

3. Group the readings by hour. The hour is the two characters after the `T` in the timestamp:

   ```python
   def by_hour(readings):
       hours = {}
       for time, temp in readings:
           hours.setdefault(time[11:13], []).append(temp)
       return hours
   ```

## Finding the hottest hour

- First compute the average of each hour:

  ```python
  averages = {hour: mean(temps) for hour, temps in by_hour(load("readings.csv")).items()}
     hottest = max(averages, key=averages.get)
  ```

- Then print it with one decimal:

  ```python
  print(f"Hottest hour: {hottest}:00 ({averages[hottest]:.1f} C)")
  ```

## Checking your work

Run the file. With the sample data you should see

```text
Hottest hour: 14:00 (31.2 C)
```

## Submitting

Add this at the bottom of your file so the autograder can import it without running the whole lab:

```python
if __name__ == "__main__":
    averages = {hour: mean(temps) for hour, temps in by_hour(load("readings.csv")).items()}
    hottest = max(averages, key=averages.get)
    print(f"Hottest hour: {hottest}:00 ({averages[hottest]:.1f} C)")
