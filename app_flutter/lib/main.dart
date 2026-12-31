import 'package:flutter/material.dart';
import 'package:image/image.dart' as img;
import 'package:image_picker/image_picker.dart';
import 'package:tflite_flutter/tflite_flutter.dart';

const List<String> classNames = [
  'well_fermented',
  'under_fermented',
  'slaty',
  'mouldy',
  'insect_damaged',
  'broken',
];

const int imageSize = 224;
const String modelAsset = 'assets/model_int8.tflite';

void main() {
  runApp(const CocoaGradeApp());
}

class CocoaGradeApp extends StatelessWidget {
  const CocoaGradeApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'CocoaGrade Cut Test',
      theme: ThemeData(useMaterial3: true),
      home: const HomePage(),
    );
  }
}

class HomePage extends StatefulWidget {
  const HomePage({super.key});

  @override
  State<HomePage> createState() => _HomePageState();
}

/// Builds the model input matrix from an image.
/// The image is resized to [imageSize] x [imageSize].
/// The matrix has shape [imageSize, imageSize, 3].
/// Pixel values are used as is (range 0-255, no scaling).
List<List<List<num>>> buildInputMatrix(img.Image image, int imageSize) {
  final resized = img.copyResize(image, width: imageSize, height: imageSize);
  return List.generate(
    resized.height,
    (y) => List.generate(
      resized.width,
      (x) {
        final p = resized.getPixel(x, y);
        return [p.r, p.g, p.b];
      },
    ),
  );
}

class _HomePageState extends State<HomePage> {
  Interpreter? _interpreter;
  bool _modelReady = false;
  bool _busy = false;
  String? _error;
  List<double>? _probabilities;

  @override
  void initState() {
    super.initState();
    _loadModel();
  }

  Future<void> _loadModel() async {
    try {
      final options = InterpreterOptions();
      _interpreter = await Interpreter.fromAsset(modelAsset, options: options);
      setState(() {
        _modelReady = true;
      });
    } catch (e) {
      setState(() {
        _error = 'Failed to load model: $e';
      });
    }
  }

  Future<void> _pickPhoto() async {
    if (!_modelReady || _busy) return;
    final picker = ImagePicker();
    final XFile? file = await picker.pickImage(source: ImageSource.gallery);
    if (file == null) return;
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      final bytes = await file.readAsBytes();
      final image = img.decodeImage(bytes);
      if (image == null) {
        throw Exception('Could not decode the image');
      }
      // Build the input matrix: shape [imageSize, imageSize, 3].
      // Values are pixel values in range 0-255 (no scaling).
      final inputMatrix = buildInputMatrix(image, imageSize);
      final input = [inputMatrix];

      // Output shape is [1, 6]; provide one row of 6 zeros.
      final output = [List<double>.filled(classNames.length, 0.0)];

      _interpreter!.run(input, output);

      setState(() {
        _busy = false;
        _probabilities = output.first;
      });
    } catch (e) {
      setState(() {
        _busy = false;
        _error = '$e';
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('CocoaGrade Cut Test')),
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            ElevatedButton(
              onPressed: _busy ? null : _pickPhoto,
              child: const Text('Pick photo'),
            ),
            if (_error != null) Text(_error!),
            if (!_modelReady) const Text('Loading model...'),
            if (_probabilities != null) ...[
              for (var i = 0; i < classNames.length; i++)
                ListTile(
                  title: Text(classNames[i]),
                  subtitle: Text(
                      '${(_probabilities![i] * 100).toStringAsFixed(1)}%'),
                ),
            ],
          ],
        ),
      ),
    );
  }
}
