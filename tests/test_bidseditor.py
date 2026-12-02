from types import SimpleNamespace
from unittest.mock import Mock

import pytest
import yaml

from bidscoin import __version__, bidseditor
from bidscoin.bids import BidsMap


@pytest.fixture
def editor_maps(tmp_path):
    """Make two maps and two synthetic source files without an imaging plugin."""
    sources = [tmp_path / f'sample{index}.nii' for index in range(2)]
    for source in sources:
        source.touch()

    def load_map(filename, runs):
        options = {'version': __version__, 'subprefix': 'sub-', 'sesprefix': 'ses-', 'bidsignore': []}
        path = tmp_path / filename
        path.write_text(yaml.safe_dump({'Options': {'bidscoin': options, 'plugins': {}}, 'Synthetic': runs}))
        return BidsMap(path, checks=(False, False, False))

    original = [
        {'provenance': str(source), 'properties': {'filename': source.name}, 'bids': {'suffix': 'T1w'}}
        for source in sources
    ]
    dataset = load_map('dataset.yaml', {'anat': original, 'func': []})
    template = load_map('template.yaml', {
        'anat': [{'properties': {'filename': 'template.*'}, 'bids': {'suffix': 'T2w'}}],
        'func': [{'properties': {'filename': 'template.*'}, 'bids': {'suffix': 'bold', 'task': 'rest'}}],
    })
    return dataset, template, sources


@pytest.mark.parametrize(('datatype', 'selector', 'suffix'), [('anat', 'T2w', 'T2w'), ('func', 0, 'bold')])
def test_change_run_keeps_matching_properties(editor_maps, datatype, selector, suffix):
    dataset, template, (source, _) = editor_maps
    run = dataset.find_run(str(source), 'Synthetic', 'anat')
    run.datatype = datatype
    # An edit made in the dialog before switching the suffix or datatype.
    run.properties['filename'] = r'sample0\.nii'
    original = run.properties.copy()
    dialog = SimpleNamespace(target_run=run, datasource=run.datasource, template_bidsmap=template, reset=Mock())

    bidseditor.EditWindow.change_run(dialog, selector)
    dialog.reset.assert_called_once_with(refresh=True)
    assert run.properties == original
    assert run.bids['suffix'] == suffix

    dataset.update('anat', run)
    matched, provenance = dataset.get_matching_run(source, 'Synthetic', runtime=True)
    assert provenance == str(source)
    assert matched.datatype == datatype
    assert matched.bids['suffix'] == suffix


def test_bulk_datatype_change_keeps_matching_properties(editor_maps, monkeypatch):
    dataset, template, sources = editor_maps
    table = Mock()
    table.currentColumn.return_value = 2
    table.selectedIndexes.return_value = [Mock(row=lambda index=index: index, column=lambda: 2) for index in range(2)]
    fields = {2: lambda index: 'anat', 3: lambda index: f'sub-0{index}_T1w', 5: lambda index: str(sources[index])}
    table.item.side_effect = lambda index, column: Mock(text=lambda: fields[column](index))
    menu = Mock()
    actions = {label: Mock() for label in ('Compare', 'Edit', 'Add', 'Remove')}
    menu.addAction.side_effect = actions.__getitem__
    menu.exec.return_value = actions['Edit']
    monkeypatch.setattr(bidseditor.QtWidgets, 'QMenu', lambda parent: menu)
    monkeypatch.setattr(bidseditor.QInputDialog, 'getItem', lambda *args, **kwargs: ('func', True))
    window = SimpleNamespace(
        tabwidget=Mock(), samples_table={'Synthetic': table}, fill_samples_table=Mock(),
        output_bidsmap=dataset, template_bidsmap=template,
    )
    window.tabwidget.currentWidget.return_value.objectName.return_value = 'Synthetic'

    bidseditor.MainWindow.samples_menu(window, Mock())

    for source in sources:
        matched, provenance = dataset.get_matching_run(source, 'Synthetic', runtime=True)
        assert provenance == str(source)
        assert matched.datatype == 'func'
        assert matched.properties['filename'] == source.name
        assert matched.bids['suffix'] == 'bold'
