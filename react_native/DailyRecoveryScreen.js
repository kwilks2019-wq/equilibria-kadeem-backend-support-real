// DailyRecoveryScreen.js
// Simple React Native screen that talks to the FastAPI backend.

import React, { useState } from "react";
import { View, Text, TextInput, Button, StyleSheet, ActivityIndicator } from "react-native";

const API_BASE_URL = "http://localhost:8000"; // change to your machine IP when using a device

export default function DailyRecoveryScreen() {
  const [sleepHours, setSleepHours] = useState("7");
  const [soreness, setSoreness] = useState("4");
  const [energy, setEnergy] = useState("7");
  const [weight, setWeight] = useState("225");
  const [reps, setReps] = useState("5");

  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [errorText, setErrorText] = useState("");

  const handleEvaluate = async () => {
    setLoading(true);
    setErrorText("");
    setResult(null);

    try {
      const payload = {
        sleep_hours: parseFloat(sleepHours),
        soreness: parseFloat(soreness),
        energy: parseFloat(energy),
        last_set_weight: parseFloat(weight),
        last_set_reps: parseInt(reps, 10),
      };

      const res = await fetch(`${API_BASE_URL}/recovery/evaluate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      if (!res.ok) {
        throw new Error(`HTTP ${res.status}`);
      }

      const data = await res.json();
      setResult(data);
    } catch (err) {
      setErrorText(`Error: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Daily Recovery Check-In</Text>

      <TextInput
        style={styles.input}
        placeholder="Sleep hours"
        keyboardType="numeric"
        value={sleepHours}
        onChangeText={setSleepHours}
      />
      <TextInput
        style={styles.input}
        placeholder="Soreness (1–10)"
        keyboardType="numeric"
        value={soreness}
        onChangeText={setSoreness}
      />
      <TextInput
        style={styles.input}
        placeholder="Energy (1–10)"
        keyboardType="numeric"
        value={energy}
        onChangeText={setEnergy}
      />
      <TextInput
        style={styles.input}
        placeholder="Last set weight"
        keyboardType="numeric"
        value={weight}
        onChangeText={setWeight}
      />
      <TextInput
        style={styles.input}
        placeholder="Last set reps"
        keyboardType="numeric"
        value={reps}
        onChangeText={setReps}
      />

      {loading ? (
        <ActivityIndicator testID="loading-indicator" />
      ) : (
        <Button title="Evaluate Recovery" onPress={handleEvaluate} />
      )}

      {!!errorText && <Text style={styles.error}>{errorText}</Text>}

      {result && (
        <View style={styles.resultBox}>
          <Text testID="recovery-score">Recovery score: {result.recovery_score}</Text>
          <Text testID="recommendation">Recommendation: {result.recommendation}</Text>
          <Text testID="today-1rm">
            Today estimated 1RM: {result.today_estimated_1rm}
          </Text>
        </View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, padding: 16, backgroundColor: "#f5f5f5" },
  title: { fontSize: 20, fontWeight: "bold", marginBottom: 16 },
  input: {
    backgroundColor: "#fff",
    borderRadius: 6,
    paddingHorizontal: 10,
    paddingVertical: 8,
    marginBottom: 10,
    borderWidth: 1,
    borderColor: "#ccc",
  },
  error: { color: "red", marginTop: 10 },
  resultBox: { marginTop: 16, padding: 12, backgroundColor: "#fff", borderRadius: 6 },
});
