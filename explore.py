from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("pm").getOrCreate()

df = spark.read.csv("data/ai4i.csv", header=True, inferSchema=True)

df.printSchema()
print(df.count())
df.show(5)
df.groupBy("Machine failure").count().show()

df.select("Type", "Torque [Nm]", "Machine failure").show(5)

df.filter(df["Machine failure"] == 1).select("Type", "Torque [Nm]", "Tool wear [min]").show(5)

df.groupBy("Machine failure").agg(
    F.round(F.avg("Torque [Nm]"), 1).alias("avg_torque"),
    F.round(F.avg("Tool wear [min]"), 1).alias("avg_wear"),
    F.round(F.avg("Rotational speed [rpm]"), 1).alias("avg_rpm")
).show()