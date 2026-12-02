from shutil import copyfile
from unittest.mock import Mock

import nibabel as nib
import numpy as np
import pytest
import yaml

import bidscoin
from bidscoin import bidseditor, templatefolder
from bidscoin.cli._bidseditor import get_parser


@pytest.mark.parametrize('installed_template', [False, True])
def test_reopen_dataset_with_mapper_template(tmp_path, monkeypatch, installed_template):
    monkeypatch.setattr(bidscoin, 'check_version', lambda: ('', None, ''))
    from bidscoin import bidsmapper

    original = templatefolder / 'bidsmap_bids2bids.yaml'
    custom = tmp_path / 'custom-template.yaml'
    copyfile(original, custom)
    override = tmp_path / 'override.yaml'
    copyfile(original, override)
    template = original.name if installed_template else custom
    expected_template = original.resolve() if installed_template else custom

    sourcefolder = tmp_path / 'source'
    anatomical = sourcefolder / 'sub-01' / 'anat'
    anatomical.mkdir(parents=True)
    nib.save(nib.Nifti1Image(np.zeros((2, 2, 2), dtype=np.int16), np.eye(4)), anatomical / 'sub-01_T1w.nii.gz')
    output = tmp_path / 'dataset'

    dataset = bidsmapper.bidsmapper(sourcefolder, output, 'bidsmap.yaml', template, ['nibabel2bids'], 'sub-', 'ses-', '', automated=True)
    assert dataset.filepath.is_file()
    options = yaml.safe_load(dataset.filepath.read_text())['Options']
    assert options['template'] == str(template)

    app = Mock()
    window = Mock()
    monkeypatch.setattr(bidseditor, 'QApplication', app)
    monkeypatch.setattr(bidseditor, 'MainWindow', window)
    monkeypatch.setattr(bidseditor, 'bidsmap_template', override)

    # A local file with the same basename must not shadow the installed template.
    if installed_template:
        copyfile(original, tmp_path / original.name)
    monkeypatch.chdir(tmp_path)
    bidseditor.bidseditor(**vars(get_parser().parse_args([str(output)])))
    assert window.call_args.args[2].filepath == expected_template

    args = get_parser().parse_args([str(output), '--template', str(override)])
    bidseditor.bidseditor(**vars(args))
    assert window.call_args.args[2].filepath == override

    # Missing recorded files are reported instead of using a different template silently.
    contents = yaml.safe_load(dataset.filepath.read_text())
    contents['Options']['template'] = str(tmp_path / 'missing-template.yaml')
    dataset.filepath.write_text(yaml.safe_dump(contents))
    with pytest.raises(FileNotFoundError, match='Use --template'):
        bidseditor.bidseditor(**vars(get_parser().parse_args([str(output)])))

    # A legacy map without provenance retains the configured fallback.
    del contents['Options']['template']
    dataset.filepath.write_text(yaml.safe_dump(contents))
    bidseditor.bidseditor(**vars(get_parser().parse_args([str(output)])))
    assert window.call_args.args[2].filepath == override
