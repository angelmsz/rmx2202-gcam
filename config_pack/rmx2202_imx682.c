/*
 * Noise Model calibrado para RMX2202_IMX682
 * Fuente: empirical_raw_pixels (uniform_wall_var_over_mean)
 * Muestras: 7 DNG(s) | ISOs: [100, 200, 400, 800, 1600, 3200, 6400]
 * Formato oficial Android ITS / BigKaka AGC 9.2 (R, Gr, Gb, B)
 */

double compute_noise_model_entry_S(int plane, int sens) {
    static double noise_model_A[] = { 5.6182807405e-07, 5.7954470730e-07, 4.8660473084e-07, 4.4901866601e-07 };
    static double noise_model_B[] = { 0.0000000000e+00, 1.3208769604e-06, 5.0796342281e-06, 1.6397948662e-07 };
    double A = noise_model_A[plane];
    double B = noise_model_B[plane];
    double s = A * sens + B;
    return s < 0.0 ? 0.0 : s;
}

double compute_noise_model_entry_O(int plane, int sens) {
    static double noise_model_C[] = { 1.4128753082e-12, 5.7268563274e-12, 4.8150556622e-12, 6.1444680342e-13 };
    static double noise_model_D[] = { 4.1957502011e-07, 2.9102250013e-06, 0.0000000000e+00, 3.7745529569e-07 };
    double C = noise_model_C[plane];
    double D = noise_model_D[plane];
    double d = C * sens * sens + D;
    return d < 0.0 ? 0.0 : d;
}
