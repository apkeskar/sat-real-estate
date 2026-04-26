import axios from "axios";

const api = axios.create({ baseURL: "/api" });

export const getCities = () => api.get("/cities").then((r) => r.data);
export const getCityDetail = (id) => api.get(`/cities/${id}`).then((r) => r.data);
export const getCityTimeSeries = (id) => api.get(`/cities/${id}/time-series`).then((r) => r.data);

export const getSatelliteMetrics = (id, year) => api.get(`/satellite/${id}/metrics/${year}`).then((r) => r.data);
export const getGrowthCorridors = (id) => api.get(`/satellite/${id}/growth-corridors`).then((r) => r.data);

export const getGrowthGrid = (id, res = 1000) => api.get(`/predictions/${id}/grid?resolution_m=${res}`).then((r) => r.data);
export const getHotspots = (id) => api.get(`/predictions/${id}/hotspots?top_n=15`).then((r) => r.data);
export const getForecastSummary = (id) => api.get(`/predictions/${id}/forecast-summary`).then((r) => r.data);

export const getCityRecommendation = (id) => api.get(`/recommendations/${id}`).then((r) => r.data);
export const getAllRecommendations = () => api.get("/recommendations/cities").then((r) => r.data);
export const getSubmarketRecommendations = (id) => api.get(`/recommendations/${id}/submarkets`).then((r) => r.data);

export const getSubmarkets = (id) => api.get(`/prices/${id}/submarkets`).then((r) => r.data);
export const getNhbResidex = (id) => api.get(`/prices/${id}/nhb-residex`).then((r) => r.data);
export const getSubmarketPriceHistory = (id, smId) => api.get(`/prices/${id}/submarket/${smId}/price-history`).then((r) => r.data);

export const getPuneProjects = () => api.get("/rera/pune/projects").then((r) => r.data);
export const getReraRefresh = () => api.post("/rera/pune/refresh").then((r) => r.data);
export const getReraSummary = () => api.get("/rera/pune/summary").then((r) => r.data);
