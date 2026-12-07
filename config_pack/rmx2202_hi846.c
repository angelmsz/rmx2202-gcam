/*
 * Noise Model calibrado para RMX2202_HI846 (Ultrawide 0.6x, sunny_hi846)
 * Fuente: HAL SENSOR_NOISE_PROFILE real (ISO 100: S=0.00012850655; ISO 669: S=0.00066735211, O=7.059143e-07)
 * Formato oficial Android ITS / BigKaka AGC 9.2 (R, Gr, Gb, B)
 */

double compute_noise_model_entry_S(int plane, int sens) {
    static double noise_model_A[] = { 9.4700450000e-07, 9.4700450000e-07, 9.4700450000e-07, 9.4700450000e-07 };
    static double noise_model_B[] = { 3.3806100000e-05, 3.3806100000e-05, 3.3806100000e-05, 3.3806100000e-05 };
    double A = noise_model_A[plane];
    double B = noise_model_B[plane];
    double s = A * sens + B;
    return s < 0.0 ? 0.0 : s;
}

double compute_noise_model_entry_O(int plane, int sens) {
    static double noise_model_C[] = { 1.6132935000e-12, 1.6132935000e-12, 1.6132935000e-12, 1.6132935000e-12 };
    static double noise_model_D[] = { 1.0000000000e-08, 1.0000000000e-08, 1.0000000000e-08, 1.0000000000e-08 };
    double C = noise_model_C[plane];
    double D = noise_model_D[plane];
    double d = C * sens * sens + D;
    return d < 0.0 ? 0.0 : d;
}
