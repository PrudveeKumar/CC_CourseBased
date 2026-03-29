// More complex example with multiple features
public class Fibonacci {
    public static int fibonacci(int n) {
        if (n <= 1) {
            return n;
        }
        return fibonacci(n - 1) + fibonacci(n - 2);
    }
    
    public static void main(String[] args) {
        int n = 10;
        
        for (int i = 0; i < n; i = i + 1) {
            System.out.println(fibonacci(i));
        }
        
        int x = 5;
        int y = 10;
        int max = x > y ? x : y;
        System.out.println(max);
    }
}
