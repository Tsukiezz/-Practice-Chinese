import 'package:flutter/material.dart';

import '../theme/app_theme.dart';
import 'brand_logo.dart';

class AuthLayout extends StatelessWidget {
  const AuthLayout({
    super.key,
    required this.title,
    required this.description,
    required this.children,
    this.onBack,
  });

  final String title, description;
  final List<Widget> children;
  final VoidCallback? onBack;

  @override
  Widget build(BuildContext context) => Theme(
        data: AppTheme.light,
        child: Scaffold(
          backgroundColor: const Color(0xFFF0F4F0),
          body: SafeArea(
            child: LayoutBuilder(
              builder: (context, constraints) => SingleChildScrollView(
                keyboardDismissBehavior:
                    ScrollViewKeyboardDismissBehavior.onDrag,
                child: Center(
                  child: Container(
                    constraints: const BoxConstraints(maxWidth: 480),
                    padding: EdgeInsets.fromLTRB(
                      20,
                      constraints.maxWidth > 600 ? 48 : 24,
                      20,
                      28,
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        Row(
                          children: [
                            if (onBack != null) ...[
                              IconButton(
                                onPressed: onBack,
                                tooltip: 'Quay lại',
                                icon: const Icon(Icons.arrow_back_rounded),
                              ),
                              const SizedBox(width: 4),
                            ],
                            const BrandLogo(size: 44),
                            const SizedBox(width: 12),
                            const Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text('HanziGo',
                                    style: TextStyle(
                                      fontSize: 22,
                                      fontWeight: FontWeight.w800,
                                      color: Color(0xFF164D3E),
                                      letterSpacing: -.7,
                                    )),
                                Text('Hán Ngữ Xanh',
                                    style: TextStyle(
                                      fontSize: 12,
                                      color: Color(0xFF62756A),
                                    )),
                              ],
                            ),
                          ],
                        ),
                        const SizedBox(height: 30),
                        Text(title,
                            style: const TextStyle(
                              fontSize: 30,
                              height: 1.2,
                              letterSpacing: -.8,
                              fontWeight: FontWeight.w800,
                              color: Color(0xFF183E31),
                            )),
                        const SizedBox(height: 10),
                        Text(description,
                            style: const TextStyle(
                              fontSize: 15,
                              height: 1.5,
                              color: Color(0xFF62756A),
                            )),
                        const SizedBox(height: 24),
                        Container(
                          padding: const EdgeInsets.all(20),
                          decoration: BoxDecoration(
                            color: Colors.white,
                            borderRadius: BorderRadius.circular(28),
                            border: Border.all(color: const Color(0xFFE1E9E1)),
                            boxShadow: const [
                              BoxShadow(
                                color: Color(0x071B4D3E),
                                blurRadius: 28,
                                offset: Offset(0, 10),
                              ),
                            ],
                          ),
                          child: Material(
                            type: MaterialType.transparency,
                            child: AutofillGroup(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.stretch,
                                children: children,
                              ),
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
              ),
            ),
          ),
        ),
      );
}
