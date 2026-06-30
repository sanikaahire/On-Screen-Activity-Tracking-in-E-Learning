import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import InceptionV3
from tensorflow.keras import layers, models

# Set up image size and directories
image_size = (299, 299)  # InceptionV3 requires 299x299 images
train_dir = r'C:\Users\kundl\Downloads\Automated\Automated\dataset\train'  # Correct path to dataset

# Image preprocessing and augmentation
datagen = ImageDataGenerator(
    rescale=1./255,
    rotation_range=20,
    width_shift_range=0.2,
    height_shift_range=0.2,
    shear_range=0.2,
    zoom_range=0.2,
    horizontal_flip=True,
    fill_mode='nearest',
    validation_split=0.2  # 20% of the data will be used for validation
)

# Flow data from directories with a validation split
train_data = datagen.flow_from_directory(
    train_dir,
    target_size=image_size,
    batch_size=3,  # Only 3 images, so we set batch_size to 3
    class_mode='categorical',
    subset='training'  # Use training data from the split
)

val_data = datagen.flow_from_directory(
    train_dir,
    target_size=image_size,
    batch_size=3,  # 3 images in validation as well
    class_mode='categorical',
    subset='validation'  # Use validation data from the split
)

# Load pre-trained InceptionV3 model without the top layers
base_model = InceptionV3(weights='imagenet', include_top=False, input_shape=(299, 299, 3))

# Freeze the base model
base_model.trainable = False

# Add custom layers on top for classification
model = models.Sequential([
    base_model,
    layers.GlobalAveragePooling2D(),
    layers.Dense(1024, activation='relu'),
    layers.Dense(2, activation='softmax')  # 2 classes: Educational, Non-Educational
])

# Compile the model
model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])

# Train the model
model.fit(train_data, validation_data=val_data, epochs=10)
