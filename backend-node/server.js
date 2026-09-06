// server.js
// Servidor Express minimo. Actua de intermediario entre un cliente
// (React, en la Fase 10) y la API de FastAPI que ya construimos.
// Ejecutar con: npm start

import express from "express";

const app = express();
const PUERTO = 4000;
const API_PYTHON = "http://127.0.0.1:8000"; // nuestra API FastAPI de la Fase 7

app.get("/api/proyectos", async (req, res) => {
  try {
    // Node llama a la API de Python, igual que lo haria React
    const respuesta = await fetch(`${API_PYTHON}/projects`);
    const datos = await respuesta.json();
    res.json(datos);
  } catch (error) {
    console.error("Error consultando la API de Python:", error.message);
    res.status(502).json({ error: "No se pudo contactar con la API de datos" });
  }
});

app.get("/api/proyectos/:id/resumen", async (req, res) => {
  const { id } = req.params;
  try {
    const respuesta = await fetch(`${API_PYTHON}/projects/${id}/summary`);
    if (respuesta.status === 404) {
      return res.status(404).json({ error: `Proyecto ${id} no encontrado` });
    }
    const datos = await respuesta.json();
    res.json(datos);
  } catch (error) {
    console.error("Error consultando la API de Python:", error.message);
    res.status(502).json({ error: "No se pudo contactar con la API de datos" });
  }
});

app.listen(PUERTO, () => {
  console.log(`Servidor Node/Express escuchando en http://127.0.0.1:${PUERTO}`);
});
