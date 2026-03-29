public class StringMath {
    public static String classify(int n) {
        if (n < 0) {
            return "negative";
        } else if (n == 0) {
            return "zero";
        } else if (n < 10) {
            return "small";
        } else if (n < 100) {
            return "medium";
        } else {
            return "large";
        }
    }

    public static double hypotenuse(double a, double b) {
        return Math.sqrt((a * a) + (b * b));
    }

    public static void main(String[] args) {
        // elif chain test
        int x = 42;
        String label = classify(x);

        // String methods
        String greeting = "Hello, World!";
        int len = greeting.length();
        char first = greeting.charAt(0);
        String upper = greeting.toUpperCase();

        // Math methods
        double h = hypotenuse(3.0, 4.0);
        int bigger = Math.max(x, 100);
        int smaller = Math.min(x, 100);

        // Increment operators
        int i = 0;
        i++;
        i++;
        i--;
    }
}
