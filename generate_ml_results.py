"""
SpaceX Landing Prediction -- ML Model Training & Evaluation
===========================================================
Trains Logistic Regression, SVM, Decision Tree, and KNN via
GridSearchCV, then saves confusion-matrix heatmaps, a model-
comparison bar chart, and a plain-text results summary.
"""

import os
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import confusion_matrix, accuracy_score

# Suppress convergence / future-deprecation noise so the console stays clean
warnings.filterwarnings("ignore")

# -- 0. Output directory ----------------------------------------------------
CHARTS_DIR = r"C:\Github\spacex-landing-prediction\charts"
os.makedirs(CHARTS_DIR, exist_ok=True)

# -- 1. Load data -----------------------------------------------------------
URL_LABELS   = ("https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/"
                "IBM-DS0321EN-SkillsNetwork/datasets/dataset_part_2.csv")
URL_FEATURES = ("https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/"
                "IBM-DS0321EN-SkillsNetwork/datasets/dataset_part_3.csv")

data = pd.read_csv(URL_LABELS)
X_raw = pd.read_csv(URL_FEATURES)

print("Labels shape : %s" % str(data.shape))
print("Features shape: %s" % str(X_raw.shape))

# -- 2. Target vector -------------------------------------------------------
Y = data["Class"].to_numpy()  # binary: 0 = did not land, 1 = land

# -- 3. Standardize features ------------------------------------------------
# StandardScaler chosen over MinMaxScaler because SVM & LogReg are
# sensitive to feature scale; zero-mean / unit-var is the safer default.
transform = StandardScaler()
X = transform.fit_transform(X_raw)

# -- 4. Train / test split --------------------------------------------------
# random_state=2 for reproducibility (matches course specification)
X_train, X_test, Y_train, Y_test = train_test_split(
    X, Y, test_size=0.2, random_state=2
)
print("Train size: %d  |  Test size: %d" % (X_train.shape[0], X_test.shape[0]))

# -- Helper: dark-themed confusion-matrix heatmap ----------------------------
BG_COLOR   = "#1a1a2e"
TEXT_COLOR  = "white"
TICK_LABELS = ["did not land", "land"]


def save_confusion_matrix(y_true, y_pred, model_name, filename):
    """Render and save an annotated confusion-matrix heatmap."""
    cm = confusion_matrix(y_true, y_pred)

    fig, ax = plt.subplots(figsize=(6, 5))
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)

    # 'Blues' colormap keeps the data points colourful against the dark bg
    sns.heatmap(
        cm, annot=True, fmt="d", cmap="Blues",
        xticklabels=TICK_LABELS, yticklabels=TICK_LABELS,
        linewidths=0.5, linecolor="grey", ax=ax,
        annot_kws={"fontsize": 14, "fontweight": "bold"},
    )
    ax.set_xlabel("Predicted labels", color=TEXT_COLOR, fontsize=12)
    ax.set_ylabel("True labels",      color=TEXT_COLOR, fontsize=12)
    ax.set_title("Confusion Matrix - %s" % model_name,
                 color=TEXT_COLOR, fontsize=14, pad=12)

    ax.tick_params(colors=TEXT_COLOR)
    plt.setp(ax.get_xticklabels(), color=TEXT_COLOR, fontsize=10)
    plt.setp(ax.get_yticklabels(), color=TEXT_COLOR, fontsize=10)

    # Colour-bar text needs explicit styling on dark backgrounds
    cbar = ax.collections[0].colorbar
    cbar.ax.yaxis.set_tick_params(color=TEXT_COLOR)
    plt.setp(cbar.ax.yaxis.get_ticklabels(), color=TEXT_COLOR)

    path = os.path.join(CHARTS_DIR, filename)
    plt.savefig(path, dpi=150, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close()
    print("  [OK] Saved %s" % path)


# -- 5. Define models & parameter grids -------------------------------------
models = [
    (
        "Logistic Regression",
        LogisticRegression(max_iter=1000),  # high max_iter avoids convergence warnings
        {
            "C": [0.01, 0.1, 1],
            "penalty": ["l2"],
            "solver": ["lbfgs"],
        },
        "cm_logreg.png",
    ),
    (
        "SVM",
        SVC(),
        {
            "kernel": ("linear", "rbf", "poly", "sigmoid"),
            "C": np.logspace(-3, 3, 5),
            "gamma": np.logspace(-3, 3, 5),
        },
        "cm_svm.png",
    ),
    (
        "Decision Tree",
        DecisionTreeClassifier(),
        {
            "criterion": ["gini", "entropy"],
            "splitter": ["best", "random"],
            "max_depth": [2, 4, 6, 8, 10, 12, 14, 16, 18],
            "max_features": ["sqrt"],  # 'auto' deprecated in sklearn >= 1.3
            "min_samples_leaf": [1, 2, 4],
            "min_samples_split": [2, 5, 10],
        },
        "cm_tree.png",
    ),
    (
        "KNN",
        KNeighborsClassifier(),
        {
            "n_neighbors": list(range(1, 11)),
            "algorithm": ["auto", "ball_tree", "kd_tree", "brute"],
            "p": [1, 2],  # Manhattan vs Euclidean
        },
        "cm_knn.png",
    ),
]

# -- 6. Train, evaluate, and save results -----------------------------------
results = []

for name, estimator, params, cm_file in models:
    print("\n" + "=" * 50)
    print("Training: %s" % name)
    print("=" * 50)

    # cv=10 as per course spec; n_jobs=-1 parallelises SVM's large grid
    gs = GridSearchCV(
        estimator, params, cv=10, scoring="accuracy",
        n_jobs=-1, return_train_score=False,
    )
    gs.fit(X_train, Y_train)

    best_params = gs.best_params_
    best_cv     = gs.best_score_
    Y_pred      = gs.predict(X_test)
    test_acc    = accuracy_score(Y_test, Y_pred)

    print("  Best params : %s" % best_params)
    print("  Best CV acc : %.4f" % best_cv)
    print("  Test acc    : %.4f" % test_acc)

    save_confusion_matrix(Y_test, Y_pred, name, cm_file)

    results.append({
        "name": name,
        "best_params": best_params,
        "best_cv_score": best_cv,
        "test_accuracy": test_acc,
    })

# -- 7. Model comparison bar chart ------------------------------------------
names      = [r["name"] for r in results]
accuracies = [r["test_accuracy"] for r in results]
bar_colors = ["#00d2ff", "#ff6384", "#36a2eb", "#ffce56"]

fig, ax = plt.subplots(figsize=(9, 5))
fig.patch.set_facecolor(BG_COLOR)
ax.set_facecolor(BG_COLOR)

bars = ax.bar(names, accuracies, color=bar_colors, edgecolor="white", width=0.55)

for bar, acc in zip(bars, accuracies):
    ax.text(
        bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.005,
        "%.4f" % acc, ha="center", va="bottom",
        color=TEXT_COLOR, fontsize=12, fontweight="bold",
    )

ax.set_ylabel("Test Accuracy", color=TEXT_COLOR, fontsize=13)
ax.set_title("SpaceX Landing Prediction - Model Comparison",
             color=TEXT_COLOR, fontsize=15, pad=12)
ax.set_ylim(0, 1.05)
ax.tick_params(colors=TEXT_COLOR)
plt.setp(ax.get_xticklabels(), color=TEXT_COLOR, fontsize=11)
plt.setp(ax.get_yticklabels(), color=TEXT_COLOR, fontsize=11)
ax.yaxis.grid(True, linestyle="--", alpha=0.3, color="white")
ax.set_axisbelow(True)
for spine in ax.spines.values():
    spine.set_color("grey")

comp_path = os.path.join(CHARTS_DIR, "ml_model_comparison.png")
plt.savefig(comp_path, dpi=150, bbox_inches="tight", facecolor=BG_COLOR)
plt.close()
print("\n[OK] Saved comparison chart: %s" % comp_path)

# -- 8. Save numerical results to text file ---------------------------------
results_path = os.path.join(CHARTS_DIR, "ml_results.txt")
best_model   = max(results, key=lambda r: r["test_accuracy"])

with open(results_path, "w", encoding="utf-8") as f:
    f.write("SpaceX Landing Prediction - ML Results Summary\n")
    f.write("=" * 55 + "\n\n")
    for r in results:
        f.write("Model: %s\n" % r["name"])
        f.write("  Best params   : %s\n" % r["best_params"])
        f.write("  Best CV score : %.4f\n" % r["best_cv_score"])
        f.write("  Test accuracy : %.4f\n\n" % r["test_accuracy"])
    f.write("-" * 55 + "\n")
    f.write("BEST MODEL: %s  (Test accuracy = %.4f)\n" % (best_model["name"], best_model["test_accuracy"]))

print("[OK] Saved results text: %s" % results_path)

# -- 9. Best model announcement ---------------------------------------------
print("\n" + "*" * 55)
print("  BEST MODEL: %s" % best_model["name"])
print("  Test Accuracy: %.4f" % best_model["test_accuracy"])
print("*" * 55)
print("\nDone - all charts and results saved to: %s" % CHARTS_DIR)
