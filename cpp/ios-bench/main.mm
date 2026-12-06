// cpp/ios-bench/main.mm
//
// Copyright (c)  2026  Moglearn
//
// One screen: times the C++ core on the recordings packed into the app, at
// several thread counts, and shows what the command-line tool's benchmark
// mode prints (docs/CPP_PHONE_MEASUREMENT.md).

#import <UIKit/UIKit.h>

#include <sys/utsname.h>
#include <unistd.h>

#include <string>
#include <vector>

int pronunciada_score_main(int argc, char *argv[]);

static NSString *RunOnce(NSString *list, int threads) {
  NSBundle *b = [NSBundle mainBundle];
  NSString *out = [NSTemporaryDirectory() stringByAppendingPathComponent:@"bench.json"];
  std::vector<std::string> a = {
      "pronunciada-score",
      "--model", [[b pathForResource:@"model.q4" ofType:@"onnx"] UTF8String],
      "--bundle", [[b pathForResource:@"pronunciada-en" ofType:@"bin"] UTF8String],
      "--list", [list UTF8String],
      "--benchmark", "--repeat", "1",
      "--num-threads", std::to_string(threads)};
  std::vector<char *> argv;
  for (auto &s : a) argv.push_back(s.data());
  // the tool prints its one line of JSON to standard output
  fflush(stdout);
  int saved = dup(STDOUT_FILENO);
  FILE *f = fopen([out UTF8String], "w");
  dup2(fileno(f), STDOUT_FILENO);
  int rc = pronunciada_score_main(static_cast<int>(argv.size()), argv.data());
  fflush(stdout);
  dup2(saved, STDOUT_FILENO);
  close(saved);
  fclose(f);
  NSString *text = [NSString stringWithContentsOfFile:out encoding:NSUTF8StringEncoding error:nil];
  return [NSString stringWithFormat:@"threads %d (exit %d)\n%@\n", threads, rc, text ?: @""];
}

@interface AppDelegate : UIResponder <UIApplicationDelegate, UIWindowSceneDelegate>
@property(strong, nonatomic) UIWindow *window;
@property(strong, nonatomic) UITextView *view;
@end

@implementation AppDelegate

- (void)add:(NSString *)s {
  NSLog(@"PRONUNCIADA-BENCH %@", s);
  dispatch_async(dispatch_get_main_queue(), ^{
    self.view.text = [self.view.text stringByAppendingString:s];
  });
}

- (BOOL)application:(UIApplication *)app didFinishLaunchingWithOptions:(NSDictionary *)opts {
  app.idleTimerDisabled = YES;
  return YES;
}

- (UISceneConfiguration *)application:(UIApplication *)app
    configurationForConnectingSceneSession:(UISceneSession *)session
                                   options:(UISceneConnectionOptions *)options {
  UISceneConfiguration *c = [[UISceneConfiguration alloc] initWithName:@"Default" sessionRole:session.role];
  c.delegateClass = [AppDelegate class];
  return c;
}

- (void)scene:(UIScene *)scene willConnectToSession:(UISceneSession *)session options:(UISceneConnectionOptions *)options {
  self.window = [[UIWindow alloc] initWithWindowScene:(UIWindowScene *)scene];
  UIViewController *vc = [UIViewController new];
  self.view = [[UITextView alloc] initWithFrame:vc.view.bounds];
  self.view.editable = NO;
  self.view.font = [UIFont monospacedSystemFontOfSize:12 weight:UIFontWeightRegular];
  self.view.autoresizingMask = UIViewAutoresizingFlexibleWidth | UIViewAutoresizingFlexibleHeight;
  self.view.contentInset = UIEdgeInsetsMake(60, 8, 40, 8);
  self.view.text = @"";
  [vc.view addSubview:self.view];
  self.window.rootViewController = vc;
  [self.window makeKeyAndVisible];
  NSString *ios = [UIDevice currentDevice].systemVersion;

  dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED, 0), ^{
    struct utsname u;
    uname(&u);
    NSProcessInfo *p = [NSProcessInfo processInfo];
    [self add:[NSString stringWithFormat:@"device %s, iOS %@, %lu cores, low power mode %d\n\n",
                                         u.machine, ios,
                                         (unsigned long)p.activeProcessorCount, p.lowPowerModeEnabled]];
    // one line per recording: wav, expected sounds, where the result goes
    NSString *dir = [[[NSBundle mainBundle] resourcePath] stringByAppendingPathComponent:@"clips"];
    NSString *tmp = NSTemporaryDirectory();
    NSMutableString *list = [NSMutableString string];
    NSArray *names = [[[NSFileManager defaultManager] contentsOfDirectoryAtPath:dir error:nil]
        sortedArrayUsingSelector:@selector(compare:)];
    int n = 0;
    for (NSString *name in names) {
      if (![name hasSuffix:@".wav"]) continue;
      NSString *stem = [name stringByDeletingPathExtension];
      [list appendFormat:@"%@/%@.wav\t%@/%@.json\t%@/%@.out.json\n", dir, stem, dir, stem, tmp, stem];
      ++n;
    }
    NSString *lp = [tmp stringByAppendingPathComponent:@"clips.tsv"];
    [list writeToFile:lp atomically:YES encoding:NSUTF8StringEncoding error:nil];
    [self add:[NSString stringWithFormat:@"%d recordings\n\n", n]];
    for (NSNumber *t in @[ @4, @6, @2, @1, @4, @6 ]) {
      [self add:RunOnce(lp, t.intValue)];
    }
    [self add:@"\ndone\n"];
  });
}

@end

int main(int argc, char *argv[]) {
  @autoreleasepool {
    return UIApplicationMain(argc, argv, nil, NSStringFromClass([AppDelegate class]));
  }
}
