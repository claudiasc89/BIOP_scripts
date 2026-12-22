"""
Import plot profiles from Fiji csv files and quantify Gaussian FWHM.
Used for line profiles of microtubules, generated using the MacroFiji microtubules_profiles20261222.

"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from scipy.signal import peak_widths
from scipy.optimize import curve_fit

# Define folder containing the CSV files
folder_path = Path(r"D:\microscopy_data\LSM980\20261208\microtubule_measure\quant")
FWHM_FACTOR = 2 * np.sqrt(2 * np.log(2))
PIXEL_SIZE_NM = 35.0  # Set to the calibrated pixel size in nanometers per pixel.
SUFFIXES_TO_COMPARE = ("SR", "jDCV", "HUY")


def get_data_from_csv(csv_folder):
    csv_data_dict = {}

    for csv_file in csv_folder.glob("*.csv"):
        # Load the CSV file into a pandas DataFrame
        df = pd.read_csv(csv_file)

        # Get the suffix from the file name
        suffix = csv_file.name.split('_')[-1].split('.')[0]  # Get the last part before the extension

        # Read ROI code
        roi_code = df.iloc[0,0]

        # Get the x and y values from the DataFrame
        x = df.iloc[:, 1].values  # Assuming the second column is x
        y = df.iloc[:, 2].values  # Assuming the third column is y

        name = str(roi_code) + "_" + str(suffix)
        # Store the data in the dictionary
        csv_data_dict[name] = {
            "x": x,
            "y": y
        }
    return csv_data_dict


def gaussian(x, baseline, amplitude, center, sigma):
    return baseline + amplitude * np.exp(-0.5 * ((x - center) / sigma) ** 2)


def normalize_suffix(suffix):
    suffix = suffix.strip().upper()
    return "CONF" if suffix == "CONFOCAL" else suffix


def create_comparison_axes(ax, suffix_count):
    axes = [ax]
    for index in range(1, suffix_count):
        extra_ax = ax.twinx()
        if index > 1:
            extra_ax.spines["right"].set_position(("outward", 55 * (index - 1)))
        axes.append(extra_ax)
    return axes


def fit_gaussian(x, y):
    """Fit one baseline-adjusted Gaussian and calculate its FWHM."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if x.ndim != 1 or y.ndim != 1 or x.size != y.size:
        raise ValueError("x and y must be one-dimensional arrays of equal length.")

    finite = np.isfinite(x) & np.isfinite(y)
    x, y = x[finite], y[finite]
    if x.size < 4:
        raise ValueError("At least four finite data points are required for fitting.")

    order = np.argsort(x)
    x, y = x[order], y[order]
    x_range = float(np.ptp(x))
    if x_range <= 0:
        raise ValueError("x values must span a non-zero range.")

    baseline = float(np.min(y))
    amplitude = float(np.max(y) - baseline)
    if amplitude <= 0:
        raise ValueError("The curve must have a non-zero intensity range.")

    peak_index = int(np.argmax(y))
    spacing = float(np.median(np.diff(x)[np.diff(x) > 0]))
    estimated_width = peak_widths(y, [peak_index], rel_height=0.5)[0][0] * spacing
    initial_sigma = max(float(estimated_width) / FWHM_FACTOR, spacing * 0.5)
    initial_sigma = min(initial_sigma, x_range * 2)

    parameters, _ = curve_fit(
        gaussian,
        x,
        y,
        p0=[baseline, amplitude, float(x[peak_index]), initial_sigma],
        bounds=(
            [-np.inf, 0, x[0], spacing * 0.1],
            [np.inf, np.inf, x[-1], x_range * 2],
        ),
        max_nfev=20000,
    )
    fitted_y = gaussian(x, *parameters)
    ss_res = np.sum((y - fitted_y) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r_squared = 1 - ss_res / ss_tot if ss_tot > 0 else np.nan
    fwhm = FWHM_FACTOR * parameters[3]
    return parameters, fwhm, r_squared, x, y


def plot_gaussian_fits(csv_data):
    """Plot one selected suffix or compare up to three suffixes for each ROI."""
    if not np.isfinite(PIXEL_SIZE_NM) or PIXEL_SIZE_NM <= 0:
        raise ValueError("PIXEL_SIZE_NM must be a finite positive value.")

    suffixes_to_plot = (
        (SUFFIXES_TO_COMPARE,)
        if isinstance(SUFFIXES_TO_COMPARE, str)
        else tuple(SUFFIXES_TO_COMPARE)
    )
    comparison_suffixes = tuple(
        normalize_suffix(suffix) for suffix in suffixes_to_plot
    )
    if (
        len(comparison_suffixes) not in (1, 2, 3)
        or len(set(comparison_suffixes)) != len(comparison_suffixes)
    ):
        raise ValueError(
            "Set SUFFIXES_TO_COMPARE to one, two, or three different suffixes."
        )

    profiles_by_roi = {}
    for key, data in csv_data.items():
        roi_code, suffix = key.rsplit("_", 1)
        suffix = normalize_suffix(suffix)
        profiles_by_roi.setdefault(roi_code, {})[suffix] = data

    comparison_profiles = {}
    for roi_code, profiles in profiles_by_roi.items():
        missing_suffixes = [
            suffix for suffix in comparison_suffixes if suffix not in profiles
        ]
        if missing_suffixes:
            print(
                f"Skipping {roi_code}: missing comparison suffix(es) "
                f"{', '.join(missing_suffixes)}."
            )
            continue
        comparison_profiles[roi_code] = {
            suffix: profiles[suffix] for suffix in comparison_suffixes
        }

    if not comparison_profiles:
        print(
            "No ROIs contain all selected suffixes: "
            f"{', '.join(comparison_suffixes)}."
        )
        return

    plots_folder = folder_path / "plots"
    plots_folder.mkdir(parents=True, exist_ok=True)

    styles = {}
    colors = list(plt.get_cmap("tab10").colors)
    custom_color_index = 2
    for index, suffix in enumerate(comparison_suffixes):
        if suffix == "CONF":
            styles[suffix] = {
                "label": "Confocal", "color": colors[0], "linestyle": "-",
            }
        elif suffix == "STED":
            styles[suffix] = {
                "label": "STED", "color": colors[1], "linestyle": "--",
            }
        else:
            styles[suffix] = {
                "label": suffix,
                "color": colors[custom_color_index],
                "linestyle": ("-", "--", ":")[index % 3],
            }
            custom_color_index += 1

    results_by_roi = {}
    for roi_code, profiles in comparison_profiles.items():
        fig, ax = plt.subplots(figsize=(8, 5))
        plot_axes = create_comparison_axes(ax, len(comparison_suffixes))
        plotted_profile = False
        x_extent = 0.0
        roi_results = {}

        for index, suffix in enumerate(comparison_suffixes):
            data = profiles[suffix]
            plot_ax = plot_axes[index]
            style = styles[suffix]
            x = np.asarray(data["x"], dtype=float) * PIXEL_SIZE_NM
            y = np.asarray(data["y"], dtype=float)
            if x.ndim != 1 or y.ndim != 1 or x.size != y.size:
                print(f"Plotting failed for {roi_code}_{suffix}: invalid x/y arrays.")
                continue

            finite = np.isfinite(x) & np.isfinite(y)
            order = np.argsort(x[finite])
            x_plot, y_plot = x[finite][order], y[finite][order]
            if x_plot.size == 0:
                print(f"Plotting failed for {roi_code}_{suffix}: no finite data.")
                continue

            center = float(x_plot[np.argmax(y_plot)])
            try:
                parameters, fwhm, r_squared, x_fit_data, _ = fit_gaussian(
                    x, y
                )
            except (RuntimeError, ValueError) as error:
                print(f"Fitting failed for {roi_code}_{suffix}: {error}")
                parameters = None
            else:
                center = float(parameters[2])

            x_relative = x_plot - center
            x_extent = max(x_extent, float(np.max(np.abs(x_relative))))
            plot_ax.plot(x_relative, y_plot, color=style["color"],
                         linestyle=style["linestyle"], marker="o",
                         markersize=3, linewidth=1,
                         label=f'{style["label"]} data')
            plotted_profile = True
            curve_result = {
                "x": x_relative,
                "y": y_plot,
                "fit_x": None,
                "fit_parameters": None,
                "fwhm_nm": None,
                "r_squared": None,
            }

            if parameters is not None:
                baseline, amplitude, _, _ = parameters
                fit_parameters = parameters.copy()
                fit_parameters[2] = 0
                x_fit = np.linspace(
                    x_fit_data[0] - center, x_fit_data[-1] - center, 500
                )
                curve_result.update(
                    fit_x=x_fit,
                    fit_parameters=fit_parameters,
                    fwhm_nm=fwhm,
                    r_squared=r_squared,
                )
                plot_ax.plot(
                    x_fit, gaussian(x_fit, *fit_parameters),
                    color=style["color"], linestyle=style["linestyle"],
                    linewidth=2,
                    label=f'{style["label"]} fit (FWHM={fwhm:.3g}, R²={r_squared:.3f})',
                )
                half_max = baseline + amplitude / 2
                plot_ax.hlines(
                    half_max, -fwhm / 2, fwhm / 2,
                    color=style["color"], linestyle=style["linestyle"],
                    linewidth=1.5, label="_nolegend_",
                )
                print(
                    f"{roi_code}_{suffix}: FWHM = {fwhm:.4g} nm, "
                    f"R² = {r_squared:.4f}"
                )
            roi_results[suffix] = curve_result

        if not plotted_profile:
            plt.close(fig)
            continue

        ax.set(
            title=(
                f"Gaussian fits: {roi_code} "
                f"(pixel size: {PIXEL_SIZE_NM:g} nm/px)"
            ),
            xlabel="Distance from fitted peak center (nm)",
        )
        if x_extent > 0:
            ax.set_xlim(-x_extent * 1.05, x_extent * 1.05)
        first_suffix = comparison_suffixes[0]
        ax.set_ylabel(
            f'{styles[first_suffix]["label"]} intensity',
            color=styles[first_suffix]["color"],
        )
        ax.tick_params(axis="y", labelcolor=styles[first_suffix]["color"])
        ax.grid(alpha=0.3)
        handles, labels = ax.get_legend_handles_labels()
        for index, suffix in enumerate(comparison_suffixes[1:], start=1):
            extra_ax = plot_axes[index]
            extra_ax.set_ylabel(
                f'{styles[suffix]["label"]} intensity',
                color=styles[suffix]["color"],
            )
            extra_ax.tick_params(
                axis="y", labelcolor=styles[suffix]["color"]
            )
            extra_handles, extra_labels = extra_ax.get_legend_handles_labels()
            handles += extra_handles
            labels += extra_labels
        ax.legend(handles, labels)
        fig.tight_layout()
        output_path = plots_folder / f"{roi_code}_gaussian_fit.png"
        fig.savefig(output_path, dpi=300, bbox_inches="tight")
        print(f"Saved plot: {output_path}")
        plt.show()
        plt.close(fig)
        results_by_roi[roi_code] = roi_results

    plot_combined_summary(
        results_by_roi, plots_folder, styles, comparison_suffixes
    )


def plot_combined_summary(
    results_by_roi, plots_folder, styles, comparison_suffixes
):
    """Save profile panels above a combined FWHM histogram."""
    if not results_by_roi:
        return

    roi_codes = list(results_by_roi)
    column_count = len(roi_codes)
    fig = plt.figure(figsize=(6 * column_count, 9))
    grid = fig.add_gridspec(2, column_count, height_ratios=(3, 1.5))
    fwhm_by_suffix = {suffix: [] for suffix in comparison_suffixes}

    for column, roi_code in enumerate(roi_codes):
        ax = fig.add_subplot(grid[0, column])
        plot_axes = create_comparison_axes(ax, len(comparison_suffixes))
        x_extent = 0.0

        for index, suffix in enumerate(comparison_suffixes):
            result = results_by_roi[roi_code][suffix]
            style = styles[suffix]
            plot_ax = plot_axes[index]
            x = result["x"]
            x_extent = max(x_extent, float(np.max(np.abs(x))))
            plot_ax.plot(
                x, result["y"], color=style["color"],
                linestyle=style["linestyle"], marker="o", markersize=3,
                linewidth=1, label=f'{style["label"]} data',
            )

            if result["fit_parameters"] is None:
                continue

            fwhm = result["fwhm_nm"]
            parameters = result["fit_parameters"]
            plot_ax.plot(
                result["fit_x"], gaussian(result["fit_x"], *parameters),
                color=style["color"], linestyle=style["linestyle"],
                linewidth=2,
                label=(
                    f'{style["label"]} fit (FWHM={fwhm:.3g} nm, '
                    f'R²={result["r_squared"]:.3f})'
                ),
            )
            baseline, amplitude = parameters[:2]
            plot_ax.hlines(
                baseline + amplitude / 2, -fwhm / 2, fwhm / 2,
                color=style["color"], linestyle=style["linestyle"],
                linewidth=1.5, label="_nolegend_",
            )
            fwhm_by_suffix[suffix].append(fwhm)

        ax.set_title(roi_code)
        ax.set_xlabel("Distance from fitted peak center (nm)")
        first_suffix = comparison_suffixes[0]
        ax.set_ylabel(
            f'{styles[first_suffix]["label"]} intensity',
            color=styles[first_suffix]["color"],
        )
        ax.tick_params(axis="y", labelcolor=styles[first_suffix]["color"])
        if x_extent > 0:
            ax.set_xlim(-x_extent * 1.05, x_extent * 1.05)
        ax.grid(alpha=0.3)
        handles, labels = ax.get_legend_handles_labels()
        for index, suffix in enumerate(comparison_suffixes[1:], start=1):
            extra_ax = plot_axes[index]
            extra_ax.set_ylabel(
                f'{styles[suffix]["label"]} intensity',
                color=styles[suffix]["color"],
            )
            extra_ax.tick_params(
                axis="y", labelcolor=styles[suffix]["color"]
            )
            extra_handles, extra_labels = extra_ax.get_legend_handles_labels()
            handles += extra_handles
            labels += extra_labels
        ax.legend(handles, labels, fontsize=8)

    histogram_ax = fig.add_subplot(grid[1, :])
    histogram_data = []
    histogram_colors = []
    histogram_labels = []
    for suffix in comparison_suffixes:
        if fwhm_by_suffix[suffix]:
            histogram_data.append(fwhm_by_suffix[suffix])
            histogram_colors.append(styles[suffix]["color"])
            histogram_labels.append(styles[suffix]["label"])

    if histogram_data:
        histogram_ax.hist(
            histogram_data, bins=50, color=histogram_colors,
            label=histogram_labels, alpha=0.65, edgecolor="black",
        )
        histogram_ax.legend()
    else:
        histogram_ax.text(
            0.5, 0.5, "No successful Gaussian fits",
            ha="center", va="center", transform=histogram_ax.transAxes,
        )
    histogram_ax.set(
        title="FWHM distribution",
        xlabel="FWHM (nm)",
        ylabel="Count",
    )
    histogram_ax.set_xlim(0, 200) # x axis limit for FWHM histogram

    fig.suptitle(
        "Gaussian profiles and FWHM distribution "
        f"(pixel size: {PIXEL_SIZE_NM:g} nm/px)"
    )
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    output_path = plots_folder / "combined_gaussian_fwhm_summary.png"
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    print(f"Saved combined figure: {output_path}")
    plt.show()
    plt.close(fig)


### MAIN ###
def main():
    csv_data = get_data_from_csv(folder_path)
    plot_gaussian_fits(csv_data)

if __name__ == "__main__":
    main()