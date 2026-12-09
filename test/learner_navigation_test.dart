import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hanzi_go/src/widgets/learner_navigation.dart';

void main() {
  testWidgets('mobile navigation reaches every learner tab', (tester) async {
    tester.view.physicalSize = const Size(320, 740);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    final selected = <int>[];
    await tester.pumpWidget(MaterialApp(
      home: Scaffold(
        bottomNavigationBar: LearnerNavigation(
          index: 0,
          onSelected: selected.add,
        ),
      ),
    ));
    for (final title in ['Bài học', 'Viết tay', 'Cá nhân']) {
      await tester.tap(find.text(title));
    }
    for (final title in ['Nghe', 'Đọc', 'Kiểm tra']) {
      await tester.tap(find.text('Khám phá'));
      await tester.pumpAndSettle();
      await tester.tap(find.text(title));
      await tester.pumpAndSettle();
    }
    expect(selected, [1, 4, 6, 2, 3, 5]);
    expect(tester.takeException(), isNull);
  });
}
