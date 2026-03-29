// Control flow: if-else, loops
public class ControlFlow {
    public static void main(String[] args) {
        int x = 5;
        
        // If-else
        if (x > 0) {
            System.out.println("Positive");
        } else if (x < 0) {
            System.out.println("Negative");
        } else {
            System.out.println("Zero");
        }
        
        // While loop
        int i = 0;
        while (i < 5) {
            System.out.println(i);
            i = i + 1;
        }
        
        // For loop
        for (int j = 0; j < 3; j = j + 1) {
            System.out.println(j);
        }
    }
}
