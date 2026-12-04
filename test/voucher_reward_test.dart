import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hanzi_go/src/services/ai_exam_service.dart';
import 'package:hanzi_go/src/widgets/voucher_reward.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';

void main() {
  testWidgets('a submitted reward opens with a copy action', (tester) async {
    const code = 'HZG0123456789';
    String? copied;
    tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(
      SystemChannels.platform,
      (call) async {
        if (call.method == 'Clipboard.setData') {
          copied = (call.arguments as Map)['text'] as String;
        }
        return null;
      },
    );
    final service = AIExamService(
      baseUrl: 'https://example.test/api',
      tokenProvider: () async => 'test-token',
      client: MockClient((request) async {
        expect(request.url.path, '/api/me/ai-exams/9/submit');
        return http.Response(
            jsonEncode({
              'feedback': {'score': 100},
              'reward_voucher': {
                'code': code,
                'discount_percent': 30,
                'is_free_month': 0,
              },
            }),
            200);
      }),
    );
    final result = await service.submitExam(9, {'a': 'b'});
    await tester.pumpWidget(MaterialApp(
      home: Scaffold(
        body: Builder(
          builder: (context) => TextButton(
            onPressed: () => showVoucherReward(context, result.rewardVoucher),
            child: const Text('Kết quả'),
          ),
        ),
      ),
    ));
    await tester.tap(find.text('Kết quả'));
    await tester.pumpAndSettle();
    expect(find.text('Chúc mừng bạn đạt 100 điểm!'), findsOneWidget);
    expect(find.text(code), findsOneWidget);
    await tester.tap(find.byTooltip('Sao chép mã'));
    await tester.pump();
    expect(copied, code);
    expect(find.byTooltip('Đã sao chép mã'), findsOneWidget);
  });
}
