from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import RandomizedSearchCV, train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, precision_score, recall_score, ConfusionMatrixDisplay
# Tree Visualisation
from sklearn.tree import export_graphviz
from IPython import display
import graphviz
from scipy.stats import randint
import pandas as pd
import os

df = pd.read_excel(os.path.abspath(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data/classification/Merged.xlsx'))) #encoding pour respecter l'encoding d'excel - quoting pour forcer pd à respecter les guillemets

#On vectorize (tfidf) les chunks:
vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(df["texte"])
#fit parcourt les chunks, établit un vocabulaire, et attribue un indexe à chaque mot (pour pouvoir comparer les vecteurs entre eux)
#transform transforme les strings en vecteurs avec un score tf-idf par mot. L'indexe de chaque mot permet de comparer les scores et les vecteurs entre eux
y = df["lable"]

#On entraîne la RandomForest
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=0, stratify=y)

clf = RandomForestClassifier(class_weight="balanced") #On ajoute balanced pour gérer le déséquilibre entre les classes (distribution non-uniforme des chunks dans les labels)
clf.fit(X_train, y_train)

y_pred = clf.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
print(classification_report(y_test, y_pred))

# #Visualizing the results:
# for i in range(5):
#     tree = clf.estimators_[1]
#     dot_data = export_graphviz(tree,
#                                feature_names=X_train.columns,
#                                filled=True,
#                                max_depth=2,
#                                impurity=False,
#                                proportion=True)
#     graph = graphviz.Source(dot_data)
#     display(graph)


param_dist = {
  'n_estimators': randint(100, 500),
  'max_depth': randint(3, 15),
  'min_samples_split': randint(2, 10),
  'min_samples_leaf': randint(1, 5)
}

# Use random search to find the best hyperparameters
rand_search = RandomizedSearchCV(
  clf, param_distributions=param_dist,
  n_iter=20, cv=5, scoring='f1_macro', #On utilise f1-macro pour scorer afin de donner le même poids à toutes les classes malgré leur déséquilibre
  n_jobs=-1, random_state=0
)
rand_search.fit(X_train, y_train)
# Create a variable for the best model
best_clf = rand_search.best_estimator_

# Print the best hyperparameters
print('Best hyperparameters:',  rand_search.best_params_)

y_best_pred = best_clf.predict(X_test)
print(classification_report(y_test, y_best_pred))

import joblib

filepath = os.path.abspath(os.path.join(os.path.dirname(__file__), 'models'))
os.makedirs(filepath, exist_ok=True)
joblib.dump(vectorizer, f"{filepath}/vectorizer.pkl")
joblib.dump(best_clf, f"{filepath}/classifier.pkl")