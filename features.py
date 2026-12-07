from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("pm").getOrCreate()
df = spark.read.csv("data/ai4i.csv", header=True, inferSchema=True)

df = df.withColumn("wear_torque", F.col("Tool wear [min]") * F.col("Torque [Nm]"))
df = df.withColumn("power", F.col("Torque [Nm]") * F.col("Rotational speed [rpm]"))

# rename to simple names
names = {
    "Air temperature [K]": "air_temp",
    "Process temperature [K]": "process_temp",
    "Rotational speed [rpm]": "rpm",
    "Torque [Nm]": "torque",
    "Tool wear [min]": "tool_wear",
    "Machine failure": "failure",
}
for old, new in names.items():
    df = df.withColumnRenamed(old, new)

# drop identifiers and leakage columns
df = df.drop("UDI", "Product ID", "TWF", "HDF", "PWF", "OSF", "RNF")

# save, then read back to check
df.write.mode("overwrite").parquet("data/clean.parquet")

check = spark.read.parquet("data/clean.parquet")
check.printSchema()
print(check.count())

