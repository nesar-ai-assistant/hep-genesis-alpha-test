# Research tools available to this code

Call them with `hep_tools.call(name, **args)` (see `hep_tools.py`). Every call is
recorded in the project's provenance ledger. Facility (HPC) tools and the agent's own
client tools are not callable from code.

## clear_session  [hep-research-aid]

Clear all datasets from session.

Returns:
    Confirmation message

## compute_histogram  [hep-research-aid]

Compute histogram for a dataset.

Returns:
    Dictionary with bin_edges and counts arrays

Parameters:
- `name` (string, required): Name of the dataset
- `bins` (integer): Number of bins (default: 50, max: 200)
- `key` (string): For dict datasets, which key to use (required for dicts)

## compute_percentiles  [hep-research-aid]

Compute percentiles for a dataset.

Returns:
    Dictionary mapping percentile values to data values

Parameters:
- `name` (string, required): Name of the dataset
- `percentiles` (string): Comma-separated percentile values to compute, each must be a number between 0 and 100. Example: "5,16,50,84,95" (default if None)
- `key` (string): For dict datasets, which key to use (required for dicts)

## compute_statistics  [hep-research-aid]

Compute summary statistics for a dataset.

Returns:
    Dictionary with min, max, mean, std for arrays.
    For dicts, returns stats for each array value.

Parameters:
- `name` (string, required): Name of the dataset

## delete_dataset  [hep-research-aid]

Delete a dataset from session.

Returns:
    Confirmation message

Parameters:
- `name` (string, required): Name of the dataset to delete

## describe_dataset  [hep-research-aid]

Get detailed info about a dataset.

Returns:
    Dictionary with full dataset metadata

Parameters:
- `name` (string, required): Name of the dataset

## get_dispatch  [hep-research-aid]

Report where compute-heavy tools currently execute (local, polaris, or perlmutter).

## get_paper_figures  [hep-research-aid]

Extract a paper's figures (plot images + their captions) from its arXiv HTML
rendering (arxiv.org/html, ar5iv fallback). Downloads each figure image and
returns per-figure captions plus the source URL. Figures are identified by
the PAPER'S OWN numbering (files named fig16.png = the paper's Figure 16).

When the user refers to specific published figures ("like Fig 9 and 16"),
pass figures="9,16" — only those are downloaded, with their captions.
Without a selection, the first max_figures are downloaded and the rest are
listed by number + short caption so you can request them in a follow-up.

PROVENANCE RULE: when you display or discuss any returned figure, always
present its caption with it and cite the paper (arXiv ID + source URL from
the result) — never show a figure detached from its caption and source.

Returns:
    JSON string: {status, files, message, metadata}. metadata.figures lists
    each figure's number, files, caption, and image URLs;
    metadata.not_downloaded lists the remaining figures' numbers+captions;
    metadata.source_url is the page the figures came from. On error,
    message explains the fallback (some papers have no HTML rendering —
    read the paper text with read_arxiv_paper then).

Parameters:
- `paper_id` (string, required): arXiv ID or URL (e.g. "2401.12345", "astro-ph/0510346", "https://arxiv.org/abs/2401.12345")
- `output_dir` (string): Directory to save figure images (a figures_<id>/ subfolder is created). Defaults to the session output directory.
- `max_figures` (integer): Image budget when no figures selection is given (default 4): leading figures are downloaded until their panel images reach this count — keep it small; the rest are listed
- `figures` (string): Specific figure numbers to fetch, by the paper's own numbering, e.g. "7,16". Overrides max_figures.

## list_agent_files  [hep-research-aid]

List all files in the out/ directory with their absolute paths.

Returns:
    list: List of absolute file paths (str) in the out/ directory

Raises:
    FileNotFoundError: If out/ directory doesn't exist

## list_datasets  [hep-research-aid]

List all datasets in session.

Returns:
    Dictionary with count and list of dataset summaries

## list_files  [hep-research-aid]

List all files in a directory.

Returns:
    String listing all files in the directory

Parameters:
- `directory` (string): Directory path to list (defaults to current directory)

## list_input_files  [hep-research-aid]

List available data files on the server.

Call this to discover what files can be loaded with load_table_data.

Returns:
    JSON with list of available filenames in the server's input directory.

## load_table_data  [hep-research-aid]

Load a numeric table into session datasets, one per column.

Understands whitespace-, comma-, semicolon- or tab-separated numeric text
(lines starting with '#' are comments; a leading column-name header row
such as ``x,y_mean,y_std`` is recognised and reported as column_names),
plus NumPy ``.npy`` arrays and ``.npz`` archives (each 1-D array of equal
length becomes a column named by its key).

Returns:
    JSON with one dataset_name per column (named <file>_col0, _col1, ...),
    column_names when the file carries a header, and skipped_keys for
    .npz entries that are not 1-D columns. Use these dataset_names in
    subsequent tools.

Parameters:
- `filename` (string, required): Name of the data file to load. Call list_input_files() to see available files. Just pass the filename string - this tool finds the file on the server.

## preview_dataset  [hep-research-aid]

Preview first N values from a dataset.

Returns:
    Dictionary with preview data as JSON-safe values

Parameters:
- `name` (string, required): Name of the dataset
- `n` (integer): Number of values to show (default: 5, max: 20)

## read_text_file  [hep-research-aid]

Read and return the contents of a text file (a PDF's text is extracted).

Returns:
    File contents as a string

Parameters:
- `filepath` (string, required): Path to the text file to read

## run_test_job  [hep-research-aid]

Run a small diagnostic job: draw random samples and return summary stats.

Use this to verify the execution path works — especially HPC dispatch.
Call set_dispatch('polaris' or 'perlmutter') first to test a facility
(exercises IRI auth, Globus staging, the scheduler, compute-node
execution, and artifact fetch-back; typically 1-3 minutes including
queue time), or set_dispatch('local') for a quick local run.

Returns:
    JSON with summary statistics (mean/stdev/min/max/percentiles), the
    hostname that executed the job, python version, and elapsed time.
    When dispatched, a samples.csv artifact is fetched back too.

Parameters:
- `distribution` (string): 'normal', 'uniform', or 'exponential' (default: normal)
- `n` (integer): Number of samples to draw, 1 to 10_000_000 (default: 100000)
- `seed` (integer): Random seed for reproducibility (optional)

## set_dispatch  [hep-research-aid]

Set where compute-heavy tools execute: 'local' (this machine), 'polaris' (ALCF, via IRI/Globus dispatch), or 'perlmutter' (NERSC). Remote sites require facility authentication (IRI + Globus Transfer tokens). Optional artifact_dir sets where job artifacts are fetched back to (e.g. a project's jobs/ directory). Returns the active dispatch configuration.

Parameters:
- `site` (string, required)
- `artifact_dir` (string)
