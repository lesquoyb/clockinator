from pathlib import Path
import adsk.core
import adsk.fusion


def run(_context):
    output = Path(__file__).resolve().parents[1] / 'output'
    app = adsk.core.Application.get()
    options = app.importManager.createSTEPImportOptions(str(output / 'clockinator-v3-assembly.step'))
    doc = app.importManager.importToNewDocument(options)
    doc.name = 'Clockinator V3'
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    bodies = list(root.bRepBodies)
    assert len(bodies) == 157 and all(body.isSolid for body in bodies[:26])

    def group(name):
        occurrence = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        occurrence.component.name = name
        return occurrence

    def assign(index, occurrence, name):
        body = bodies[index].moveToComponent(occurrence)
        body.name = name

    enclosure = group('Enclosure')
    assign(0, enclosure, 'Lower shell with four switch plate supports')
    assign(1, enclosure, 'Lid with four mounting posts')
    controls = group('Controls')
    for index, name in enumerate(('Switch plate', 'Light key', 'Stop key', 'Snooze key'), 2):
        assign(index, controls, name)
    for index, corner in enumerate(('Rear left', 'Front left', 'Rear right', 'Front right')):
        mounting = group(corner + ' lid fastener')
        assign(6 + index, mounting, 'Nut keeper')
        for offset, label in enumerate(('Keeper screw M3 x 12', 'Keeper nut M3',
                                        'Underside closure screw M3 x 12', 'Closure nut M3')):
            assign(10 + 4 * index + offset, mounting, label)
    display = group('WeAct 3.7-inch display')
    for index in range(26, len(bodies)):
        assign(index, display, f'Display module solid {index - 25:03d}')
    assert root.bRepBodies.count == 0
    assert sum(o.component.bRepBodies.count for o in root.occurrences) == len(bodies)
    root.isOriginFolderLightBulbOn = False
    view = app.activeViewport
    camera = view.camera
    camera.eye = adsk.core.Point3D.create(18, 15, 24)
    camera.target = adsk.core.Point3D.create(0, 0, -5)
    camera.upVector = adsk.core.Vector3D.create(0, 1, 0)
    camera.isFitView = True
    view.camera = camera
    view.refresh()
    manager = design.exportManager
    assert manager.execute(manager.createFusionArchiveExportOptions(str(output / 'clockinator-v3-assembly.f3d')))
    print(doc.name, root.occurrences.count, len(bodies))
