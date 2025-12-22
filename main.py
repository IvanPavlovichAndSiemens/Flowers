import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras import layers, models
import numpy as np

# 👇 Налаштування генераторів
datagen = ImageDataGenerator(
    rescale=1. / 255,
    validation_split=0.2,
    rotation_range=20,
    zoom_range=0.2,
    horizontal_flip=True)

train = datagen.flow_from_directory(
    "dataset/train",
    target_size=(224,224),
    class_mode="categorical"
)

val = datagen.flow_from_directory(
    "dataset/validation",
    target_size=(224,224),
    class_mode="categorical"
)

# 👇 Побудова моделі CNN
model = models.Sequential([
    layers.Conv2D(32, (3, 3), activation='relu', input_shape=(224, 224, 3)),
    layers.MaxPooling2D(2, 2),

    layers.Conv2D(64, (3, 3), activation='relu'),
    layers.MaxPooling2D(2, 2),

    layers.Conv2D(128, (3, 3), activation='relu'),
    layers.MaxPooling2D(2, 2),

    layers.Flatten(),
    layers.Dense(128, activation='relu'),
    layers.Dense(12, activation='softmax')  # 4 класи
])

model.compile(optimizer='adam',
              loss='categorical_crossentropy',
              metrics=['accuracy'])

model.summary()

# 👇 Навчання
history = model.fit(
    train,
    epochs=25,
    validation_data=val)

# 👇 Збереження моделі
model.save('classifier_2.0.h5')
