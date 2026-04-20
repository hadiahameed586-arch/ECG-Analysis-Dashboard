 clc;clear;close all;
%% ========== LOAD ECG ==========
data = load('C:\Users\hp\Desktop\202m (6)\202m (6).mat');
ecg = data.val(:);
fs = 360;t = (0:length(ecg)-1)/fs;
%% ========== PREPROCESS ==========
ecg = ecg - mean(ecg);ecg = ecg / std(ecg);
[b,a] = butter(2,[5 15]/(fs/2),'bandpass');
ecg_filt = filtfilt(b,a,ecg);
%% ========== R-PEAK DETECTION ==========
diffSig = diff([0; ecg_filt]);sqSig = diffSig.^2;
intSig = movmean(sqSig, round(0.15*fs));
threshold = mean(intSig) + 0.45*std(intSig);
[~, locs] = findpeaks(intSig, ...
    'MinPeakHeight', threshold, ...
    'MinPeakDistance', round(0.25*fs));
% Refine peaks
r_locs = zeros(size(locs));
for i = 1:length(locs)
    left = max(locs(i)-round(0.08*fs),1);
    right = min(locs(i)+round(0.08*fs),length(ecg_filt));
    [~, idx] = max(ecg_filt(left:right));
    r_locs(i) = left + idx - 1;
end
r_locs = unique(r_locs);
%% ========== RR INTERVALS ==========
rr = diff(r_locs)/fs;
rr = rr(rr > 0.3 & rr < 2.0);
%% ========== TIME DOMAIN ==========
meanRR = mean(rr);meanHR = 60/meanRR;SDNN = std(rr);
RMSSD = sqrt(mean(diff(rr).^2));
NN50 = sum(abs(diff(rr)) > 0.05);
pNN50 = (NN50/length(rr))*100;
fprintf('\n--- TIME DOMAIN ---\n');
fprintf('Mean HR = %.2f bpm\n', meanHR);
fprintf('SDNN = %.4f s\n', SDNN);
fprintf('RMSSD = %.4f s\n', RMSSD);
fprintf('pNN50 = %.2f %%\n', pNN50);
%% ========== FREQUENCY DOMAIN ==========
t_rr = cumsum(rr);fs_interp = 4;
t_interp = t_rr(1):1/fs_interp:t_rr(end);
rr_interp = interp1(t_rr, rr, t_interp, 'spline');
rr_detrend = rr_interp - mean(rr_interp);
N = length(rr_detrend);f = (0:N-1)*(fs_interp/N);
PSD = abs(fft(rr_detrend)).^2 / N;
% Bands
VLF = (f >= 0.0033 & f < 0.04);LF  = (f >= 0.04 & f < 0.15);
HF  = (f >= 0.15 & f < 0.4);VLF_power = sum(PSD(VLF))
;LF_power  = sum(PSD(LF));HF_power  = sum(PSD(HF));
LF_HF_ratio = LF_power / HF_power;
fprintf('\n--- FREQUENCY DOMAIN ---\n');
fprintf('VLF Power = %.4f\n', VLF_power);
fprintf('LF Power = %.4f\n', LF_power);
fprintf('HF Power = %.4f\n', HF_power);
fprintf('LF/HF Ratio = %.4f\n', LF_HF_ratio);
%% ========== PLOTS ==========
figure;subplot(3,1,1);
plot(t, ecg_filt); hold on;
plot(r_locs/fs, ecg_filt(r_locs),'r*');
title('ECG with R-peaks');
xlabel('Time (s)');grid on;
subplot(3,1,2);(rr,'-o');
title('RR Interval (Time Domain)');xlabel('Beat');
ylabel('RR (s)');grid on;subplot(3,1,3);
plot(f, PSD);xlim([0 0.5]);
title('HRV Power Spectrum (Frequency Domain)');
xlabel('Frequency (Hz)');ylabel('Power');grid on;