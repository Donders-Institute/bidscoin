Options
=======

BIDScoin has different options and settings (see below) that can be adjusted per dataset bidsmap or, when you want to customize the default, set as default in the :doc:`template bidsmap <bidsmap_indepth>`. There are separate settings for BIDScoin and for the individual plugins that can be edited by double clicking the corresponding fields. Installed plugins can be removed or added to extend BIDScoin's functionality.

.. figure:: ./_static/bidseditor_options.png
   :scale: 75%

   The bidseditor options window with the different settings for BIDScoin and its plugins. The user can manage the plugins that will be used with the :guilabel:`Add` (as shown here) and :guilabel:`Remove` buttons, and save the current options to the template bidsmap by using the :guilabel:`Set as default` button.

.. note::
   A few more adjustable global settings can be found in your ``[home]/.bidscoin'/[version]/'config.toml`` file (the original file will be automatically recreated from source when deleted)

BIDScoin
--------

These setting can be used by all the BIDScoin tools:

- ``version``: Used to check for version conflicts between the installed version (see ../bidscoin/version.txt) and the version that was used to create the bidsmap, or between the installed version and the latest online version.
- ``bidsignore``: Semicolon-separated list of (non-BIDS) data types that you want to include but that do not pass a BIDS `validation test <https://github.com/bids-standard/bids-validator#bidsignore>`__. These files are added to the ``.bidsignore`` file. Example: ``bidsignore: extra_data/;rTMS/;myfile.txt;yourfile.csv``
- ``subprefix``: The prefix before the subject label in the source data folder, e.g. 'patient-' if the source data is in ``raw/patient-001/ses-01/..``
- ``sesprefix``: Idem for the session label
- ``datatypes``: Datatypes that are converted to BIDS. This can be useful for ignoring/excluding specific data types (without changing their mappings)
- ``unknowntypes``: Datatypes that are not part of BIDS but that are converted to a BIDS-like entries in the BIDS folder
- ``ignoretypes``: Datatypes that are excluded/not converted"""
- ``anon``: Set this anonymization flag to 'y' to round off age and to discard acquisition date from the metadata
- ``stripsuffix``: Strips off the suffix from bids-values (to reduce redundancy within filenames)
- ``unzip``: Wildcard pattern to select tarball/zip-files in the source folders that need to be unzipped (in a tempdir) to expose the data. Use for instance '\*.tar.gz' if your source data looks like ``sub-01\01_MPRAGE\dcmfiles.tar.gz``, etc

The core working of BIDScoin and its plugins can be tested by clicking the corresponding :guilabel:`Test` button and inspection of the terminal output.

.. _dcm2niix2bids-plugin:

dcm2niix2bids - plugin
----------------------

The :ref:`dcm2niix2bids plugin <dcm2niix2bids>` is a default plugin that converts DICOM and PAR/REC data to BIDS. It relies on `dcm2niix <https://github.com/rordenlab/dcm2niix>`__, for which you can set the following options:

- ``command``: Command to run dcm2niix from the terminal, such as:

  - ``dcm2niix`` (if the executable is already present on your path)
  - ``module add dcm2niix/v1.0.20210317; dcm2niix`` (if you use a module system)
  - ``PATH=/opt/dcm2niix/bin:$PATH; dcm2niix`` (prepend the path to your executable)
  - ``/opt/dcm2niix/bin/dcm2niix`` (specify the fullpath to the executable)
  - ``C:\"Program Files"\dcm2niix\dcm2niix.exe`` (use quotes to deal with whitespaces in your fullpath)

- ``args``: Argument string that is passed as input to dcm2niix to customize its behavior, e.g. ``-z n -i y`` for ignoring derived data and having uncompressed output data.
- ``meta``: The file extensions of the associated / equally named (meta)data source files that are copied over as BIDS (sidecar) files, such as ``['.json', '.tsv', '.tsv.gz']``. You can use this to enrich json sidecar files or add data that is not supported by this plugin. For instance, with each PET DICOM image you can put a small json file with key-value pairs that are not contained in the DICOM header (such as ``{InjectedRadioactivity: 400, InjectedMass: 10}``). NB: Data entered in the meta table of the bidseditor GUI always has priority over data in source json files, which itself has priority over dcm2niix-generated json data.
- ``fallback``: Appends unhandled dcm2niix suffixes to the `acq` label if 'y' (recommended, else the suffix data is discarded)

.. tip::
   - Use the :guilabel:`Set as default` button to put your custom dcm2niix command in your template bidsmap so that you don't have to adjust it anymore for every new study
   - SPM users may want to use '-z n', which produces unzipped NIfTI's
   - Install ``pigz`` to speed-up dm2niix (search the web for more help)

.. _events2bids-plugin:

events2bids - plugin
--------------------

The :ref:`events2bids plugin <events2bids>` is a default plugin that converts NeuroBS Presentation log files to BIDS events tsv-files. The settings for this plugin are:

- ``table``: The `name of the Presentation table <https://www.neurobs.com/pres_docs/html/03_presentation/07_data_reporting/01_logfiles/index.html>`__ that is parsed to generate the output table, i.e. one out of "events", "stimulus", "video" or "survey". The "events" table has a standardized format and is therefore set as default.
- ``extraInfo``: The number of standard attribute items in PsychoPy output data
- ``meta``: The file extensions of the associated / equally named (meta)data source files that are copied over as BIDS (sidecar) files. See the dcm2niix2bids plugin item above for more info

spec2nii2bids - plugin
----------------------

The :ref:`spec2nii2bids plugin <spec2nii2bids>` is an optional bidscoiner plugin for spectroscopy data. It relies on `spec2nii <https://github.com/wtclarke/spec2nii>`__, for which you can set the following options:

- ``command``: Command to run spec2nii, such as ``spec2nii`` (see the dcm2niix plugin for more examples to set the path)
- ``args``: Argument string that is passed as input to spec2nii to customize its behavior
- ``meta``: The file extensions of the associated / equally named (meta)data source files that are copied over as BIDS (sidecar) files, such as ``['.json', '.tsv', '.tsv.gz']``. You can use this to enrich json sidecar files or add data that is not supported by this plugin. NB: Data entered in the meta table of the bidseditor GUI always has priority over data in source json files, which itself has priority over dcm2niix-generated json data.
- ``multiraid``: The mapVBVD argument for selecting the multiraid Twix file to load (default = 2, i.e. 2nd file)

nibabel2bids - plugin
---------------------

The :ref:`nibabel2bids plugin <nibabel2bids>` is an optional bidscoiner plugin that converts the wide variety of `nibabel <https://nipy.org/nibabel>`__ datatypes to BIDS. The following options can be set:

- ``ext``: The (nibabel) file extension of the output data, i.e. ``.nii.gz`` or ``.nii``
- ``meta``: The file extensions of the associated / equally named (meta)data source files that are copied over as BIDS (sidecar) files, such as ``['.json', '.tsv', '.tsv.gz', '.bval', '.bvec']``. You can use this to enrich json sidecar files or add data that is not supported by this plugin. For instance, in this way you can still convert a NIfTI dataset that was previously created with dcm2niix to BIDS. NB: Data entered in the meta table of the bidseditor GUI always has priority over data in source json files, which itself has priority over dcm2niix-generated json data.

.. note::
   Typically, nibabel2bids does not produce any json sidecar files, so as a user you need to provide for that yourself. You can look up the fields required by the BIDS specification and enter that information in the metadata tables of the bidseditor or put it in json files next to your source data.
