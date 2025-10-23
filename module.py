import os
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout, GlobalAveragePooling2D, BatchNormalization
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau
from tensorflow.keras.applications import EfficientNetB0
from tensorflow.keras.metrics import AUC, Precision, Recall 
from tensorflow.keras.losses import CategoricalCrossentropy


# --- Settings ---
DATASET_DIR = 'dataset'
MODEL_DIR = 'model'
MODEL_PATH = os.path.join(MODEL_DIR, 'brain_tumor_model.h5')
IMG_SIZE = (224, 224)
BATCH_SIZE = 32
EPOCHS = 50
FINE_TUNE_EPOCHS = 20

# --- Create model output directory ---
os.makedirs(MODEL_DIR, exist_ok=True)

# --- Data generators with enhanced augmentation ---
datagen = ImageDataGenerator(
    rescale=1. / 255,
    validation_split=0.2,
    rotation_range=30,
    width_shift_range=0.2,
    height_shift_range=0.2,
    shear_range=0.2,
    zoom_range=0.2,
    horizontal_flip=True,
    brightness_range=[0.8, 1.2],
    channel_shift_range=20.0,
    fill_mode='nearest'
)

train_generator = datagen.flow_from_directory(
    DATASET_DIR,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    subset='training',
    shuffle=True
)

val_generator = datagen.flow_from_directory(
    DATASET_DIR,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    subset='validation',
    shuffle=False
)

num_classes = train_generator.num_classes

# --- Load EfficientNetB0 base model ---
base_model = EfficientNetB0(
    input_shape=(IMG_SIZE[0], IMG_SIZE[1], 3),
    include_top=False,
    weights='imagenet'
)
base_model.trainable = False  # Freeze initially

# --- Build the model ---
model = Sequential([
    base_model,
    GlobalAveragePooling2D(),
    Dense(128, activation='relu'),
    BatchNormalization(),
    Dropout(0.5),
    Dense(num_classes, activation='softmax')  # Multi-class classification
])

# --- Compile model with label smoothing ---
loss_fn = CategoricalCrossentropy(label_smoothing=0.1)
model.compile(
    optimizer='adam',
    loss=loss_fn,
    metrics=['accuracy', AUC(name='auc'), Precision(), Recall()]
)

# --- Callbacks ---
callbacks = [
    EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True),
    ModelCheckpoint(MODEL_PATH, save_best_only=True),
    ReduceLROnPlateau(monitor='val_loss', factor=0.2, patience=3, min_lr=1e-6)
]

# --- Train (initial training) ---
history = model.fit(
    train_generator,
    epochs=EPOCHS,
    validation_data=val_generator,
    callbacks=callbacks
)

# --- Fine-tune last layers of base model ---
# Unfreeze last 50 layers for fine-tuning
for layer in base_model.layers[-50:]:
    layer.trainable = True

# Re-compile with lower learning rate
model.compile(
    optimizer=tf.keras.optimizers.Adam(1e-5),
    loss=loss_fn,
    metrics=['accuracy', AUC(name='auc'), Precision(), Recall()]
)

# --- Fine-tuning ---
history_finetune = model.fit(
    train_generator,
    epochs=FINE_TUNE_EPOCHS,
    validation_data=val_generator,
    callbacks=callbacks
)

# --- Evaluate the model ---
loss, accuracy, auc_score, precision, recall = model.evaluate(val_generator)
print(f"\n✅ Validation Accuracy: {accuracy:.4f}")
print(f"✅ AUC: {auc_score:.4f} | Precision: {precision:.4f} | Recall: {recall:.4f}")

# --- Save final model ---
model.save(MODEL_PATH)
print(f"✅ Model saved to {MODEL_PATH}")
