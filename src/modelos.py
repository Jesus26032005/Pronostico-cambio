from dividir import dividir
from sklearn.linear_model import LinearRegression

train, test = dividir()
y_test = test["dato"]
# La línea base predice cada valor usando el dato del período anterior.
prediccion_base = test["rezago_1"]

print(test[["fecha","dato", "rezago_1", "rezago_2"]].head(10))

x_columns = [f'rezago_{i}' for i in range(1,6)]
x_train = train[x_columns]
x_test = test[x_columns]

y_train = train["dato"]
regresion_lineal = LinearRegression()
# Ajustar solo con train evita que el modelo aprenda de los datos de test.
regresion_lineal.fit(x_train, y_train)
prediccion_regression = regresion_lineal.predict(x_test)

print("Intercept (valor de y cuando x es 0):", regresion_lineal.intercept_)
print("Coeficientes (pendientes):", regresion_lineal.coef_)