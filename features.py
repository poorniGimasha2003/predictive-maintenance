from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("pm").getOrCreate()
df = spark.read.csv("data/ai4i.csv", header=True, inferSchema=True)

df = df.withColumn("wear_torque", F.col("Tool wear [min]") * F.col("Torque [Nm]"))

df.select("Tool wear [min]", "Torque [Nm]", "wear_torque").show(5)

df.groupBy("Machine failure").agg(
    F.round(F.avg("wear_torque"), 1).alias("avg_wear_torque")
).show()