import 'package:cg_app/main.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:image/image.dart' as img;

void main() {
  test('buildInputMatrix returns a 224x224x3 matrix', () {
    final image = img.Image(width: 4, height: 4);
    final matrix = buildInputMatrix(image, 224);
    expect(matrix.length, 224);
    for (var i = 0; i < 224; i++) {
      expect(matrix[i].length, 224);
      for (var j = 0; j < 224; j++) {
        expect(matrix[i][j].length, 3);
      }
    }
  });
}
