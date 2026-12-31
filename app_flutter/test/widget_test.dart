import 'package:cg_app/main.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  testWidgets('CocoaGradeApp builds', (WidgetTester tester) async {
    await tester.pumpWidget(const CocoaGradeApp());
    expect(find.text('CocoaGrade Cut Test'), findsOneWidget);
    expect(find.text('Pick photo'), findsOneWidget);
  });
}
