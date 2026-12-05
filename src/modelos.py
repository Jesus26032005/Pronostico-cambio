from dividir import dividir
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error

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


print("Error con regresión lineal")
print("Intercept (valor de y cuando x es 0):", regresion_lineal.intercept_)
print("Coeficientes (pendientes):", regresion_lineal.coef_)

print("Error cuadratico medio (MSE): ", round(mean_squared_error(y_test, prediccion_regression), 6))
print("Error absoluto medio (MAE): ", round(mean_absolute_error(y_test, prediccion_regression), 6))

suma_cuadraticos = sum((y_test - prediccion_regression)**2)
media_cuadraticos = round(suma_cuadraticos / len(y_test), 6)
print("MSE calculado manualmente: ", media_cuadraticos)

suma_absolutos = sum(abs(y_test - prediccion_regression))
media_absolutos = round(suma_absolutos / len(y_test), 6)
print("MAE calculado manualmente: ", media_absolutos)

print("Error con línea base")
print("MSE línea base: ", round(mean_squared_error(y_test, prediccion_base), 6))
print("MAE línea base: ", round(mean_absolute_error(y_test, prediccion_base), 6))
